"""Deterministic reconciliation matching.

Version 1 intentionally matches only on normalized claimant name and ISIN.
It does not perform fuzzy matching or infer missing claimant names.
"""

from __future__ import annotations

import argparse
import uuid
from decimal import Decimal
from pathlib import Path
from typing import Iterable

import pandas as pd

from app.ingest.evidence import extract_evidence_records
from app.ingest.excel import ingest_summary_workbook
from app.ingest.pdf import ingest_pdf_evidence
from app.models.domain import (
    MatchStatus,
    NormalizedEvidenceRecord,
    NormalizedSummaryHolding,
    ReconciliationBatchResult,
    ReconciliationResult,
)
from app.reconcile.normalization import normalize_evidence_records, normalize_summary_holdings


def reconcile_holdings(
    summaries: Iterable[NormalizedSummaryHolding],
    evidence_records: Iterable[NormalizedEvidenceRecord],
) -> ReconciliationBatchResult:
    """Reconcile summary holdings against evidence records using v1 exact keys."""

    summary_rows = list(summaries)
    _require_normalized_summaries(summary_rows)
    evidence_rows = list(evidence_records)
    _require_normalized_evidence(evidence_rows)
    evidence_index = _index_evidence(evidence_rows)
    results = [_reconcile_one(summary, evidence_index) for summary in summary_rows]
    matched = sum(1 for result in results if result.match_status != MatchStatus.NO_MATCH)

    return ReconciliationBatchResult(
        total_summary_records=len(summary_rows),
        matched_records=matched,
        unmatched_records=len(summary_rows) - matched,
        results=results,
    )


def write_reconciliation_results_csv(
    batch: ReconciliationBatchResult,
    output_path: str | Path,
) -> Path:
    """Write reconciliation results to CSV."""

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([result.model_dump(mode="json") for result in batch.results]).to_csv(output, index=False)
    return output


def _reconcile_one(
    summary: NormalizedSummaryHolding,
    evidence_index: dict[tuple[str, str], list[NormalizedEvidenceRecord]],
) -> ReconciliationResult:
    summary_claimant = _summary_claimant_name(summary)
    summary_isin = summary.primary_isin
    key = (summary_claimant, summary_isin)
    candidates = evidence_index.get(key, [])

    if not candidates:
        return _result(
            summary=summary,
            evidence=None,
            status=MatchStatus.NO_MATCH,
            amount_difference=None,
            confidence=Decimal("0"),
            notes="No evidence candidate with matching normalized claimant and ISIN.",
        )

    if len(candidates) > 1:
        best = _best_candidate(summary, candidates)
        return _result(
            summary=summary,
            evidence=best,
            status=MatchStatus.MULTIPLE_CANDIDATES,
            amount_difference=_amount_difference(summary, best),
            confidence=Decimal("0.50"),
            notes=f"{len(candidates)} evidence candidates with matching normalized claimant and ISIN.",
        )

    evidence = candidates[0]
    difference = _amount_difference(summary, evidence)
    if difference == 0:
        status = MatchStatus.EXACT_MATCH
        confidence = Decimal("1")
        notes = "Claimant, ISIN, and nominal amount match exactly."
    elif _within_one_percent(summary.nominal_amount, difference):
        status = MatchStatus.CLOSE_MATCH
        confidence = Decimal("0.85")
        notes = "Claimant and ISIN match; amount difference is within 1%."
    else:
        status = MatchStatus.ISIN_ONLY_MATCH
        confidence = Decimal("0.60")
        notes = "Claimant and ISIN match; amount difference exceeds 1%."

    return _result(
        summary=summary,
        evidence=evidence,
        status=status,
        amount_difference=difference,
        confidence=confidence,
        notes=notes,
    )


def _index_evidence(
    records: Iterable[NormalizedEvidenceRecord],
) -> dict[tuple[str, str], list[NormalizedEvidenceRecord]]:
    index: dict[tuple[str, str], list[NormalizedEvidenceRecord]] = {}
    for record in records:
        claimant = record.claimant_name or record.subfund_name or record.client_name
        if not claimant or not record.isin:
            continue
        index.setdefault((claimant, record.isin), []).append(record)
    return index


def _result(
    *,
    summary: NormalizedSummaryHolding,
    evidence: NormalizedEvidenceRecord | None,
    status: MatchStatus,
    amount_difference: Decimal | None,
    confidence: Decimal,
    notes: str,
) -> ReconciliationResult:
    evidence_id = evidence.evidence_id if evidence else None
    reconciliation_id = _reconciliation_id(summary, evidence_id, status)
    return ReconciliationResult(
        reconciliation_id=reconciliation_id,
        summary_claimant_name=_summary_claimant_name(summary),
        summary_isin=summary.primary_isin,
        summary_nominal_amount=summary.nominal_amount,
        evidence_id=evidence_id,
        evidence_claimant_name=_evidence_claimant_name(evidence),
        evidence_isin=evidence.isin if evidence else None,
        evidence_nominal_amount=evidence.nominal_amount if evidence else None,
        match_status=status,
        amount_difference=amount_difference,
        confidence=confidence,
        notes=notes,
    )


def _summary_claimant_name(summary: NormalizedSummaryHolding) -> str:
    return summary.claimant_name or summary.subfund_name or summary.client_name


def _evidence_claimant_name(evidence: NormalizedEvidenceRecord | None) -> str | None:
    if evidence is None:
        return None
    return evidence.claimant_name or evidence.subfund_name or evidence.client_name


def _amount_difference(summary: NormalizedSummaryHolding, evidence: NormalizedEvidenceRecord) -> Decimal | None:
    if evidence.nominal_amount is None:
        return None
    return abs(summary.nominal_amount - evidence.nominal_amount)


def _within_one_percent(summary_amount: Decimal, difference: Decimal | None) -> bool:
    if difference is None:
        return False
    if summary_amount == 0:
        return difference == 0
    return difference <= (summary_amount * Decimal("0.01"))


def _best_candidate(
    summary: NormalizedSummaryHolding,
    candidates: list[NormalizedEvidenceRecord],
) -> NormalizedEvidenceRecord:
    return min(
        candidates,
        key=lambda candidate: (
            _amount_difference(summary, candidate) is None,
            _amount_difference(summary, candidate) or Decimal("Infinity"),
        ),
    )


def _require_normalized_summaries(summaries: Iterable[NormalizedSummaryHolding]) -> None:
    for summary in summaries:
        if not isinstance(summary, NormalizedSummaryHolding):
            raise TypeError("matcher requires NormalizedSummaryHolding inputs")


def _require_normalized_evidence(records: Iterable[NormalizedEvidenceRecord]) -> None:
    for record in records:
        if not isinstance(record, NormalizedEvidenceRecord):
            raise TypeError("matcher requires NormalizedEvidenceRecord inputs")


def _reconciliation_id(
    summary: NormalizedSummaryHolding,
    evidence_id: str | None,
    status: MatchStatus,
) -> str:
    identity = "|".join(
        [
            str(summary.source_workbook),
            summary.source_sheet,
            str(summary.source_row),
            str(summary.source_column),
            evidence_id or "",
            status.value,
        ]
    )
    return str(uuid.uuid5(uuid.NAMESPACE_URL, identity))


def main() -> None:
    parser = argparse.ArgumentParser(description="Run deterministic v1 reconciliation.")
    parser.add_argument("summary_workbook", type=Path)
    parser.add_argument("evidence_dir", type=Path)
    parser.add_argument("--output", type=Path, default=Path("outputs/reconciliation_results.csv"))
    args = parser.parse_args()

    summary_result = ingest_summary_workbook(args.summary_workbook)
    pdf_result = ingest_pdf_evidence(args.evidence_dir)
    evidence_result = extract_evidence_records(pdf_result.pages)
    normalized_summaries = normalize_summary_holdings(summary_result.holdings)
    normalized_evidence = normalize_evidence_records(evidence_result.records)
    batch = reconcile_holdings(normalized_summaries, normalized_evidence)
    write_reconciliation_results_csv(batch, args.output)

    print(f"Reconciled {batch.total_summary_records} summary records.")
    print(f"Matched {batch.matched_records}; unmatched {batch.unmatched_records}.")
    print(f"Wrote {args.output}.")


if __name__ == "__main__":
    main()
