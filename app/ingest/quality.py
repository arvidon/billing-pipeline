"""Quality reporting for candidate evidence extraction."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


def build_quality_report(
    evidence_csv: str | Path,
    *,
    rejected_amounts_csv: str | Path | None = None,
    date_classifications_csv: str | Path | None = None,
    duplicate_candidates_csv: str | Path | None = None,
    example_count: int = 20,
) -> str:
    """Build a Markdown quality report from an EvidenceRecord CSV."""

    frame = pd.read_csv(evidence_csv)
    has_date = frame[["as_of_date", "filing_date", "transaction_date"]].notna().any(axis=1)
    confidence = frame["confidence"].value_counts(dropna=False).sort_index()
    examples = _example_records(frame, example_count)
    suspicious = _suspicious_records(frame)
    rejected = _read_optional_csv(rejected_amounts_csv)
    date_classifications = _read_optional_csv(date_classifications_csv)
    duplicates = _read_optional_csv(duplicate_candidates_csv)
    rejection_reasons = _list_value_counts(rejected, "rejection_reasons")
    date_types = (
        date_classifications["date_type"].value_counts().sort_index()
        if not date_classifications.empty and "date_type" in date_classifications
        else pd.Series(dtype=int)
    )
    duplicate_groups = (
        duplicates["duplicate_fingerprint"].nunique()
        if not duplicates.empty and "duplicate_fingerprint" in duplicates
        else 0
    )
    remaining_suspicious_amounts = int(
        (
            frame["nominal_amount"].notna()
            & ((frame["nominal_amount"] < 100_000) | frame["nominal_amount"].between(81_000_000, 82_000_000))
        ).sum()
    )
    populated_dates = int(has_date.sum())
    unstructured_dates = (
        int(date_classifications["populated_field"].isna().sum())
        if not date_classifications.empty and "populated_field" in date_classifications
        else 0
    )

    lines = [
        "# Evidence Extraction Quality Report",
        "",
        "This report describes unverified candidate EvidenceRecords. It does not validate holdings.",
        "",
        "## Coverage",
        "",
        f"- Total records extracted: {len(frame)}",
        f"- Records with ISIN: {int(frame['isin'].notna().sum())}",
        f"- Records with nominal amount: {int(frame['nominal_amount'].notna().sum())}",
        f"- Records with date: {int(has_date.sum())}",
        f"- Records with currency: {int(frame['currency'].notna().sum())}",
        f"- Records missing ISIN: {int(frame['isin'].isna().sum())}",
        f"- Records missing amount: {int(frame['nominal_amount'].isna().sum())}",
        f"- Rejected false-positive amount candidates: {len(rejected)}",
        f"- Remaining obvious suspicious amounts: {remaining_suspicious_amounts}",
        f"- Duplicate candidate records flagged: {len(duplicates)}",
        f"- Duplicate candidate groups: {duplicate_groups}",
        "",
        "## Records By Confidence",
        "",
        "| Confidence | Records |",
        "|---:|---:|",
    ]
    lines.extend(f"| {score} | {count} |" for score, count in confidence.items())
    lines.extend(
        [
            "",
            "## Precision Improvements",
            "",
            f"- Amount validation rejected {len(rejected)} numeric candidates instead of promoting them to nominal amounts.",
            f"- Post-validation obvious suspicious amounts remaining: {remaining_suspicious_amounts}.",
            f"- Date classification detected {len(date_classifications)} contextual dates, populated {populated_dates} EvidenceRecords with supported structured dates, and left {unstructured_dates} classifications unstructured.",
            "- Duplicate detection flags records for review without deleting them.",
            "",
            "## Rejected Amount Reasons",
            "",
            "| Reason | Rejected candidates |",
            "|---|---:|",
        ]
    )
    lines.extend(f"| {reason} | {count} |" for reason, count in rejection_reasons.items())
    lines.extend(
        [
            "",
            "## Date Classification Distribution",
            "",
            "| Date type | Detected dates |",
            "|---|---:|",
        ]
    )
    lines.extend(f"| {date_type} | {count} |" for date_type, count in date_types.items())
    lines.extend(
        [
            "",
            "## Remaining Risks And Suspicious Records",
            "",
            "- Validation removes obvious postal codes, event IDs, references, and below-threshold values, but candidate amounts still require later review.",
            "- Maturity, coupon, and unclassified dates remain in diagnostics/evidence text and do not populate structured EvidenceRecord date fields.",
            "- Repeated source documents can produce near-duplicate candidate facts with different evidence IDs.",
            "- `fee_entity`, `claimant_name`, and `subfund_name` are usually empty because deterministic PDF extraction does not yet reliably identify legal roles.",
            "- OCR-candidate pages are intentionally absent from EvidenceRecords until OCR is implemented.",
            "",
            f"Suspicious-record rules flagged {len(suspicious)} records for review.",
            "",
            "## 20 Example EvidenceRecords",
            "",
            _markdown_table(examples),
            "",
            "## Suspicious Record Examples",
            "",
            _markdown_table(suspicious.head(20)),
            "",
            "## Rejected Amount Examples",
            "",
            _markdown_table(rejected.head(20)),
            "",
            "## Duplicate Candidate Examples",
            "",
            _markdown_table(duplicates.head(20)),
            "",
        ]
    )
    return "\n".join(lines)


def write_quality_report(
    evidence_csv: str | Path,
    output_path: str | Path,
    *,
    rejected_amounts_csv: str | Path | None = None,
    date_classifications_csv: str | Path | None = None,
    duplicate_candidates_csv: str | Path | None = None,
) -> Path:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        build_quality_report(
            evidence_csv,
            rejected_amounts_csv=rejected_amounts_csv,
            date_classifications_csv=date_classifications_csv,
            duplicate_candidates_csv=duplicate_candidates_csv,
        ),
        encoding="utf-8",
    )
    return output


def _example_records(frame: pd.DataFrame, count: int) -> pd.DataFrame:
    columns = [
        "evidence_id",
        "client_name",
        "isin",
        "currency",
        "nominal_amount",
        "as_of_date",
        "source_page",
        "confidence",
        "evidence_text",
    ]
    sorted_frame = frame.sort_values(["confidence", "client_name", "source_page"], ascending=[False, True, True])
    return sorted_frame[columns].head(count).copy()


def _suspicious_records(frame: pd.DataFrame) -> pd.DataFrame:
    dates = pd.concat(
        [
            pd.to_datetime(frame["as_of_date"], errors="coerce"),
            pd.to_datetime(frame["filing_date"], errors="coerce"),
            pd.to_datetime(frame["transaction_date"], errors="coerce"),
        ],
        axis=1,
    )
    suspicious_date = dates.apply(lambda column: (column.dt.year < 2020) | (column.dt.year > 2024)).any(axis=1)
    suspicious_amount = (
        frame["nominal_amount"].notna()
        & ((frame["nominal_amount"] < 100_000) | frame["nominal_amount"].between(81_000_000, 82_000_000))
    )
    missing_amount = frame["nominal_amount"].isna()
    suspicious = frame[suspicious_date | suspicious_amount | missing_amount].copy()
    suspicious["suspicion_reason"] = [
        ", ".join(
            reason
            for condition, reason in (
                (bool(suspicious_amount.loc[index]), "amount resembles metadata/address/event ID"),
                (bool(suspicious_date.loc[index]), "date outside expected matter window"),
                (bool(missing_amount.loc[index]), "missing candidate amount"),
            )
            if condition
        )
        for index in suspicious.index
    ]
    columns = [
        "evidence_id",
        "client_name",
        "isin",
        "nominal_amount",
        "as_of_date",
        "source_page",
        "confidence",
        "suspicion_reason",
        "evidence_text",
    ]
    return suspicious[columns]


def _read_optional_csv(path: str | Path | None) -> pd.DataFrame:
    if path is None or not Path(path).exists() or Path(path).stat().st_size == 0:
        return pd.DataFrame()
    try:
        return pd.read_csv(path)
    except pd.errors.EmptyDataError:
        return pd.DataFrame()


def _list_value_counts(frame: pd.DataFrame, column: str) -> dict[str, int]:
    if frame.empty or column not in frame:
        return {}
    counts: dict[str, int] = {}
    for value in frame[column].dropna().astype(str):
        for reason in value.strip("[]").replace("'", "").split(","):
            normalized = reason.strip()
            if normalized:
                counts[normalized] = counts.get(normalized, 0) + 1
    return dict(sorted(counts.items()))


def _markdown_table(frame: pd.DataFrame) -> str:
    display = frame.fillna("").astype(str).copy()
    if "evidence_text" in display:
        display["evidence_text"] = display["evidence_text"].str.slice(0, 140)
    header = "| " + " | ".join(display.columns) + " |"
    divider = "|" + "|".join("---" for _ in display.columns) + "|"
    rows = ["| " + " | ".join(value.replace("|", "\\|") for value in row) + " |" for row in display.values]
    return "\n".join([header, divider, *rows])


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate evidence extraction quality report.")
    parser.add_argument("evidence_csv", type=Path)
    parser.add_argument("--output", type=Path, default=Path("outputs/evidence_quality_report.md"))
    parser.add_argument("--rejected-amounts", type=Path, default=Path("outputs/rejected_amount_candidates.csv"))
    parser.add_argument("--date-classifications", type=Path, default=Path("outputs/date_classifications.csv"))
    parser.add_argument("--duplicate-candidates", type=Path, default=Path("outputs/duplicate_candidates.csv"))
    args = parser.parse_args()

    write_quality_report(
        args.evidence_csv,
        args.output,
        rejected_amounts_csv=args.rejected_amounts,
        date_classifications_csv=args.date_classifications,
        duplicate_candidates_csv=args.duplicate_candidates,
    )
    print(f"Wrote {args.output}.")


if __name__ == "__main__":
    main()
