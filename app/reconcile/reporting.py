"""Reporting helpers for reconciliation results."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from app.models.domain import MatchStatus, ReconciliationBatchResult, ReconciliationResult


REPORTING_COLUMNS = [
    "reconciliation_id",
    "claimant_name",
    "isin",
    "summary_amount",
    "evidence_amount",
    "difference",
    "match_status",
    "confidence",
]


def reconciliation_dataframe(results: ReconciliationBatchResult | list[ReconciliationResult]) -> pd.DataFrame:
    """Return reconciliation results in the stable reporting shape."""

    rows = results.results if isinstance(results, ReconciliationBatchResult) else results
    return pd.DataFrame(
        [
            {
                "reconciliation_id": result.reconciliation_id,
                "claimant_name": result.summary_claimant_name,
                "isin": result.summary_isin,
                "summary_amount": result.summary_nominal_amount,
                "evidence_amount": result.evidence_nominal_amount,
                "difference": result.amount_difference,
                "match_status": result.match_status.value,
                "confidence": result.confidence,
            }
            for result in rows
        ],
        columns=REPORTING_COLUMNS,
    )


def write_reconciliation_csv(
    results: ReconciliationBatchResult | list[ReconciliationResult],
    output_path: str | Path,
) -> Path:
    """Write reconciliation results using the reporting column contract."""

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    reconciliation_dataframe(results).to_csv(output, index=False)
    return output


def reconciliation_summary(results: ReconciliationBatchResult | list[ReconciliationResult]) -> dict[str, int]:
    """Summarize reconciliation result counts by status."""

    rows = results.results if isinstance(results, ReconciliationBatchResult) else results
    summary = {status.value: 0 for status in MatchStatus}
    for result in rows:
        summary[result.match_status.value] += 1
    summary["total"] = len(rows)
    return summary
