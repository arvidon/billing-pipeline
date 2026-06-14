"""CSV exports for billing allocation results."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pandas as pd

from app.models.domain import AllocationResult


ALLOCATION_EXPORT_COLUMNS = [
    "claimant_name",
    "verified_holdings",
    "ownership_percentage",
    "allocated_fee",
]


def allocation_dataframe(results: Iterable[AllocationResult]) -> pd.DataFrame:
    """Return allocation results in the stable CSV export shape."""

    return pd.DataFrame(
        [
            {
                "claimant_name": result.claimant,
                "verified_holdings": result.verified_holdings,
                "ownership_percentage": result.ownership_percentage,
                "allocated_fee": result.allocated_fee,
            }
            for result in results
        ],
        columns=ALLOCATION_EXPORT_COLUMNS,
    )


def write_allocation_csv(results: Iterable[AllocationResult], output_path: str | Path) -> Path:
    """Write allocation results as CSV."""

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    allocation_dataframe(results).to_csv(output, index=False)
    return output
