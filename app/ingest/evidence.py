"""Deterministic extraction of candidate EvidenceRecord objects."""

from __future__ import annotations

import argparse
import re
import uuid
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Iterable

import pandas as pd

from app.ingest.pdf import ingest_pdf_evidence
from app.ingest.validators import amount_context_score, validate_amount_candidate
from app.models.domain import (
    ClaimantAttributionMethod,
    DateClassification,
    DuplicateCandidate,
    EvidenceExtractionResult,
    EvidenceRecord,
    PdfPageExtraction,
    RejectedAmountCandidate,
)


ISIN_RE = re.compile(r"\b[A-Z]{2}[A-Z0-9]{9}\d\b")
CURRENCY_RE = re.compile(r"\b(?:USD|CHF|SGD|EUR|GBP|JPY|AUD|CAD)\b", re.IGNORECASE)
AMOUNT_RE = re.compile(r"\b(?:\d{1,3}(?:,\d{3})+|\d{4,})(?:\.\d+)?\b")
DATE_PATTERNS = (
    re.compile(r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b"),
    re.compile(r"\b\d{4}-\d{1,2}-\d{1,2}\b"),
    re.compile(r"\b\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{2,4}\b", re.I),
    re.compile(r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*[-\s]+\d{1,2}(?:,|[-\s])+\d{2,4}\b", re.I),
)
DATE_FORMATS = (
    "%d/%m/%Y",
    "%d/%m/%y",
    "%m/%d/%Y",
    "%m/%d/%y",
    "%Y-%m-%d",
    "%d %b %Y",
    "%d %B %Y",
    "%b %d %Y",
    "%B %d %Y",
    "%b-%d-%y",
    "%b-%d-%Y",
)
MIN_NOMINAL_AMOUNT = Decimal("1000")
DEFAULT_MINIMUM_NOMINAL = Decimal("100000")
DATE_TYPE_TERMS = {
    "statement_date": ("statement date", "as of", "as at", "period:"),
    "filing_date": ("filing date", "filed on", "filed"),
    "trade_date": ("trade date", "traded on", "trade dated"),
    "settlement_date": ("settlement date", "settled on", "value date"),
    "coupon_date": ("coupon date", "cpn", "coupon"),
    "maturity_date": ("maturity date", "matures", "maturity", "perp", "perpetual"),
}


def extract_evidence_records(
    pages: Iterable[PdfPageExtraction],
    *,
    context_chars: int = 240,
    minimum_nominal: Decimal = DEFAULT_MINIMUM_NOMINAL,
) -> EvidenceExtractionResult:
    """Convert readable PDF pages into unverified candidate evidence records."""

    records: list[EvidenceRecord] = []
    rejected_amounts: list[RejectedAmountCandidate] = []
    date_classifications: list[DateClassification] = []
    for page in pages:
        if page.needs_ocr or not page.extracted_text:
            continue

        for match in ISIN_RE.finditer(page.extracted_text.upper()):
            isin = match.group(0)
            snippet = _context(page.extracted_text, match.start(), match.end(), context_chars)
            currencies = extract_currencies(snippet)
            amounts, rejected = _candidate_amounts_for_isin(
                snippet,
                isin,
                minimum_nominal=minimum_nominal,
            )
            rejected_amounts.extend(
                RejectedAmountCandidate(
                    document_id=page.document_id,
                    source_page=page.page_number,
                    isin=isin,
                    candidate_amount=candidate.amount,
                    rejection_reasons=list(candidate.reasons),
                    evidence_text=snippet,
                )
                for candidate in rejected
            )
            classified_dates = classify_dates(snippet)
            date_classifications.extend(
                DateClassification(
                    document_id=page.document_id,
                    source_page=page.page_number,
                    isin=isin,
                    detected_date=detected_date,
                    date_type=date_type,
                    populated_field=populated_field,
                    evidence_text=snippet,
                )
                for detected_date, date_type, populated_field in classified_dates
            )
            candidate_amounts = amounts or [None]

            for amount in candidate_amounts:
                currency = currencies[0] if currencies else None
                as_of_date, filing_date, transaction_date = _structured_dates(classified_dates)
                confidence = _confidence(
                    amount=amount,
                    currency=currency,
                    classified_dates=classified_dates,
                    snippet=snippet,
                    isin=isin,
                )
                evidence_id = _evidence_id(page, isin, amount, snippet)
                fingerprint = evidence_fingerprint(
                    document_family(page.document_path),
                    isin,
                    amount,
                    as_of_date or filing_date or transaction_date,
                )
                claimant_name, claimant_attribution_method = _attribute_claimant(
                    original_claimant=None,
                    investor_folder=page.investor_folder,
                )
                records.append(
                    EvidenceRecord(
                        evidence_id=evidence_id,
                        document_id=page.document_id,
                        source_page=page.page_number,
                        source_cell=None,
                        client_name=page.investor_folder,
                        fee_entity=None,
                        claimant_name=claimant_name,
                        subfund_name=None,
                        isin=isin,
                        currency=currency,
                        nominal_amount=amount,
                        as_of_date=as_of_date,
                        filing_date=filing_date,
                        transaction_date=transaction_date,
                        evidence_text=snippet,
                        confidence=confidence,
                        extraction_method="deterministic_regex_context",
                        evidence_fingerprint=fingerprint,
                        claimant_attribution_method=claimant_attribution_method,
                    )
                )

    duplicate_candidates = find_duplicate_candidates(records, pages)
    return EvidenceExtractionResult(
        record_count=len(records),
        records=records,
        rejected_amounts=_unique_rejected_amounts(rejected_amounts),
        date_classifications=_unique_date_classifications(date_classifications),
        duplicate_candidates=duplicate_candidates,
    )


def extract_isins(text: str) -> list[str]:
    return list(dict.fromkeys(ISIN_RE.findall(text.upper())))


def extract_currencies(text: str) -> list[str]:
    return list(dict.fromkeys(match.upper() for match in CURRENCY_RE.findall(text)))


def extract_nominal_amounts(text: str) -> list[Decimal]:
    amounts: list[Decimal] = []
    for raw in AMOUNT_RE.findall(text):
        amount = Decimal(raw.replace(",", ""))
        if amount >= MIN_NOMINAL_AMOUNT and not Decimal("1900") <= amount <= Decimal("2100") and amount not in amounts:
            amounts.append(amount)
    return amounts


def extract_dates(text: str) -> list[date]:
    dates: list[date] = []
    for pattern in DATE_PATTERNS:
        for raw in pattern.findall(text):
            parsed = _parse_date(raw)
            if parsed and parsed not in dates:
                dates.append(parsed)
    return dates


def classify_dates(text: str) -> list[tuple[date, str, str | None]]:
    """Classify detected dates using nearby contextual labels."""

    classifications: list[tuple[date, str, str | None]] = []
    for pattern in DATE_PATTERNS:
        for match in pattern.finditer(text):
            parsed = _parse_date(match.group(0))
            if not parsed:
                continue
            context = _context(text, match.start(), match.end(), 80).lower()
            date_type = _date_type(context)
            populated_field = {
                "statement_date": "as_of_date",
                "filing_date": "filing_date",
                "trade_date": "transaction_date",
                "settlement_date": "transaction_date",
            }.get(date_type)
            item = (parsed, date_type, populated_field)
            if item not in classifications:
                classifications.append(item)
    return classifications


def evidence_records_to_dataframe(records: Iterable[EvidenceRecord]) -> pd.DataFrame:
    return pd.DataFrame([record.model_dump(mode="json") for record in records])


def write_evidence_records_csv(result: EvidenceExtractionResult, output_path: str | Path) -> Path:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    evidence_records_to_dataframe(result.records).to_csv(output, index=False)
    return output


def entity_attribution_report_dataframe(records: Iterable[EvidenceRecord]) -> pd.DataFrame:
    """Return claimant attribution provenance for evidence records."""

    rows = []
    for record in records:
        inherited = record.claimant_attribution_method == ClaimantAttributionMethod.INHERITED_FROM_INVESTOR_FOLDER
        rows.append(
            {
                "evidence_id": record.evidence_id,
                "investor_folder": record.client_name,
                "original_claimant": "" if inherited else record.claimant_name,
                "attributed_claimant": record.claimant_name,
                "attribution_method": record.claimant_attribution_method.value,
            }
        )
    return pd.DataFrame(
        rows,
        columns=[
            "evidence_id",
            "investor_folder",
            "original_claimant",
            "attributed_claimant",
            "attribution_method",
        ],
    )


def write_entity_attribution_report_csv(records: Iterable[EvidenceRecord], output_path: str | Path) -> Path:
    """Write claimant attribution provenance for evidence records."""

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    entity_attribution_report_dataframe(records).to_csv(output, index=False)
    return output


def write_extraction_diagnostics(
    result: EvidenceExtractionResult,
    *,
    rejected_amounts_path: str | Path,
    date_classifications_path: str | Path,
    duplicate_candidates_path: str | Path,
) -> tuple[Path, Path, Path]:
    """Write auditable validation and duplicate-detection diagnostics."""

    rejected_output = Path(rejected_amounts_path)
    dates_output = Path(date_classifications_path)
    duplicates_output = Path(duplicate_candidates_path)
    for output in (rejected_output, dates_output, duplicates_output):
        output.parent.mkdir(parents=True, exist_ok=True)

    _models_to_dataframe(result.rejected_amounts, RejectedAmountCandidate).to_csv(
        rejected_output,
        index=False,
    )
    _models_to_dataframe(result.date_classifications, DateClassification).to_csv(
        dates_output,
        index=False,
    )
    _models_to_dataframe(result.duplicate_candidates, DuplicateCandidate).to_csv(
        duplicates_output,
        index=False,
    )
    return rejected_output, dates_output, duplicates_output


def _attribute_claimant(
    *,
    original_claimant: str | None,
    investor_folder: str | None,
) -> tuple[str | None, ClaimantAttributionMethod]:
    if original_claimant and original_claimant.strip():
        return original_claimant, ClaimantAttributionMethod.EXTRACTED_FROM_DOCUMENT
    if investor_folder and investor_folder.strip():
        return investor_folder, ClaimantAttributionMethod.INHERITED_FROM_INVESTOR_FOLDER
    return None, ClaimantAttributionMethod.UNKNOWN


def _context(text: str, start: int, end: int, context_chars: int) -> str:
    return text[max(0, start - context_chars) : min(len(text), end + context_chars)].strip()


def _parse_date(raw: str) -> date | None:
    normalized = raw.replace(",", " ").replace("  ", " ").strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(normalized, fmt).date()
        except ValueError:
            continue
    return None


def _structured_dates(
    classifications: list[tuple[date, str, str | None]],
) -> tuple[date | None, date | None, date | None]:
    as_of_date = next((value for value, _, field in classifications if field == "as_of_date"), None)
    filing_date = next((value for value, _, field in classifications if field == "filing_date"), None)
    transaction_date = next((value for value, _, field in classifications if field == "transaction_date"), None)
    return as_of_date, filing_date, transaction_date


def _confidence(
    *,
    amount: Decimal | None,
    currency: str | None,
    classified_dates: list[tuple[date, str, str | None]],
    snippet: str,
    isin: str,
) -> Decimal:
    structured_amount = _structured_amount_after_isin(snippet, isin)
    score = Decimal("0.50")
    if amount is not None and structured_amount == amount and currency is not None:
        score = Decimal("0.85")
    elif amount is not None and currency is not None:
        score = Decimal("0.70")
    elif amount is not None or currency is not None or classified_dates:
        score = Decimal("0.50")
    if amount is not None:
        score += amount_context_score(snippet)
    if any(field is not None for _, _, field in classified_dates):
        score += Decimal("0.05")
    return max(Decimal("0.10"), min(Decimal("1.0"), score))


def _evidence_id(page: PdfPageExtraction, isin: str, amount: Decimal | None, snippet: str) -> str:
    identity = f"{page.document_id}|{page.page_number}|{isin}|{amount}|{snippet}"
    return str(uuid.uuid5(uuid.NAMESPACE_URL, identity))


class _Rejected:
    def __init__(self, amount: Decimal, reasons: tuple[str, ...]) -> None:
        self.amount = amount
        self.reasons = reasons


def _candidate_amounts_for_isin(
    snippet: str,
    isin: str,
    *,
    minimum_nominal: Decimal,
) -> tuple[list[Decimal], list[_Rejected]]:
    isin_index = snippet.upper().find(isin.upper())
    accepted: list[tuple[int, Decimal]] = []
    rejected: list[_Rejected] = []
    for match in AMOUNT_RE.finditer(snippet):
        amount = Decimal(match.group(0).replace(",", ""))
        before = snippet[match.start() - 1 : match.start()]
        after = snippet[match.end() : match.end() + 1]
        if before in {"-", "_"} or after in {"-", "_"} or before.isdigit() or after.isdigit():
            rejected.append(_Rejected(amount, ("embedded_identifier",)))
            continue
        amount_context = _context(snippet, match.start(), match.end(), 70)
        validation = validate_amount_candidate(
            amount,
            context=amount_context,
            raw_value=match.group(0),
            minimum_nominal=minimum_nominal,
        )
        if validation.accepted:
            accepted.append((abs(match.start() - isin_index), amount))
        else:
            rejected.append(_Rejected(amount, validation.reasons))
    return ([min(accepted, key=lambda item: item[0])[1]] if accepted else []), rejected


def _structured_amount_after_isin(snippet: str, isin: str) -> Decimal | None:
    match = re.search(rf"{re.escape(isin)}\s+([\d,]+(?:\.\d+)?)", snippet, re.I)
    if not match:
        return None
    amount = Decimal(match.group(1).replace(",", ""))
    if amount < MIN_NOMINAL_AMOUNT or Decimal("1900") <= amount <= Decimal("2100"):
        return None
    return amount


def _date_type(context: str) -> str:
    for date_type, terms in DATE_TYPE_TERMS.items():
        if any(term in context for term in terms):
            return date_type
    return "unclassified"


def document_family(path: Path) -> str:
    """Return a conservative normalized family name for duplicate detection."""

    text = path.stem.casefold()
    text = re.sub(r"\b(?:beilage|anlage|appendix|attachment|redacted|n)\b", " ", text)
    text = re.sub(r"\d+(?:\.\d+)*", " ", text)
    text = re.sub(r"[^a-z]+", " ", text)
    tokens = [token.rstrip("ens") for token in text.split() if len(token) > 2]
    return f"{path.parent.name.casefold()}:{' '.join(tokens[:8])}"


def evidence_fingerprint(
    family: str,
    isin: str | None,
    amount: Decimal | None,
    evidence_date: date | None,
) -> str:
    identity = f"{family}|{isin or ''}|{amount or ''}|{evidence_date or ''}"
    return str(uuid.uuid5(uuid.NAMESPACE_URL, identity))


def find_duplicate_candidates(
    records: list[EvidenceRecord],
    pages: Iterable[PdfPageExtraction],
) -> list[DuplicateCandidate]:
    paths = {page.document_id: page.document_path for page in pages}
    groups: dict[str, list[EvidenceRecord]] = {}
    for record in records:
        evidence_date = record.as_of_date or record.filing_date or record.transaction_date
        if record.nominal_amount is None or evidence_date is None:
            continue
        groups.setdefault(record.evidence_fingerprint or "", []).append(record)

    duplicates: list[DuplicateCandidate] = []
    for fingerprint, group in groups.items():
        document_ids = {record.document_id for record in group}
        if len(group) < 2 or len(document_ids) < 2:
            continue
        for record in group:
            evidence_date = record.as_of_date or record.filing_date or record.transaction_date
            duplicates.append(
                DuplicateCandidate(
                    duplicate_fingerprint=fingerprint,
                    document_family=document_family(paths[record.document_id]),
                    evidence_id=record.evidence_id,
                    document_id=record.document_id,
                    source_page=record.source_page,
                    isin=record.isin,
                    nominal_amount=record.nominal_amount,
                    evidence_date=evidence_date,
                    evidence_text=record.evidence_text,
                )
            )
    return duplicates


def _models_to_dataframe(items: list, model_type: type) -> pd.DataFrame:
    if items:
        return pd.DataFrame([item.model_dump(mode="json") for item in items])
    return pd.DataFrame(columns=list(model_type.model_fields))


def _unique_rejected_amounts(items: list[RejectedAmountCandidate]) -> list[RejectedAmountCandidate]:
    unique: dict[tuple[str, int, str, Decimal, tuple[str, ...]], RejectedAmountCandidate] = {}
    for item in items:
        key = (
            item.document_id,
            item.source_page,
            item.isin,
            item.candidate_amount,
            tuple(item.rejection_reasons),
        )
        unique[key] = item
    return list(unique.values())


def _unique_date_classifications(items: list[DateClassification]) -> list[DateClassification]:
    unique: dict[tuple[str, int, str, date, str], DateClassification] = {}
    for item in items:
        key = (item.document_id, item.source_page, item.isin, item.detected_date, item.date_type)
        unique[key] = item
    return list(unique.values())


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract candidate evidence records from readable PDFs.")
    parser.add_argument("source_dir", type=Path)
    parser.add_argument("--output", type=Path, default=Path("outputs/evidence_records.csv"))
    parser.add_argument("--rejected-amounts-output", type=Path, default=Path("outputs/rejected_amount_candidates.csv"))
    parser.add_argument("--date-classifications-output", type=Path, default=Path("outputs/date_classifications.csv"))
    parser.add_argument("--duplicates-output", type=Path, default=Path("outputs/duplicate_candidates.csv"))
    parser.add_argument("--minimum-nominal", type=Decimal, default=DEFAULT_MINIMUM_NOMINAL)
    args = parser.parse_args()

    pdf_result = ingest_pdf_evidence(args.source_dir)
    evidence_result = extract_evidence_records(pdf_result.pages, minimum_nominal=args.minimum_nominal)
    write_evidence_records_csv(evidence_result, args.output)
    write_extraction_diagnostics(
        evidence_result,
        rejected_amounts_path=args.rejected_amounts_output,
        date_classifications_path=args.date_classifications_output,
        duplicate_candidates_path=args.duplicates_output,
    )
    print(f"Extracted {evidence_result.record_count} candidate EvidenceRecords.")
    print(f"Rejected {len(evidence_result.rejected_amounts)} suspicious amount candidates.")
    print(f"Classified {len(evidence_result.date_classifications)} detected dates.")
    print(f"Flagged {len(evidence_result.duplicate_candidates)} duplicate candidate records.")
    print(f"Wrote {args.output}.")


if __name__ == "__main__":
    main()
