"""Pro-rata billing allocation from verified holdings."""

from __future__ import annotations

from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from typing import Iterable

import pandas as pd

from app.models.domain import AllocationResult, VerifiedHolding


def allocate_pro_rata(
    verified_holdings: Iterable[VerifiedHolding],
    total_fee_amount: Decimal,
) -> list[AllocationResult]:
    """Allocate a total fee amount pro-rata by claimant verified holdings."""

    if not isinstance(total_fee_amount, Decimal):
        total_fee_amount = Decimal(str(total_fee_amount))
    if total_fee_amount < 0:
        raise ValueError("total fee amount cannot be negative")

    holdings_by_claimant: dict[str, Decimal] = defaultdict(lambda: Decimal("0"))
    for holding in verified_holdings:
        holdings_by_claimant[holding.claimant_name] += holding.verified_nominal_amount

    total_verified_holdings = sum(holdings_by_claimant.values(), Decimal("0"))
    if total_verified_holdings <= 0:
        raise ValueError("total verified holdings must be greater than zero")

    results = []
    for claimant in sorted(holdings_by_claimant):
        claimant_verified_holdings = holdings_by_claimant[claimant]
        claimant_share = claimant_verified_holdings / total_verified_holdings
        results.append(
            AllocationResult(
                claimant=claimant,
                verified_holdings=claimant_verified_holdings,
                ownership_percentage=claimant_share * Decimal("100"),
                allocated_fee=claimant_share * total_fee_amount,
            )
        )
    return results


def allocation_dataframe(results: Iterable[AllocationResult]) -> pd.DataFrame:
    """Return allocation results as a dataframe."""

    return pd.DataFrame([result.model_dump(mode="json") for result in results])


def write_allocation_csv(results: Iterable[AllocationResult], output_path: str | Path) -> Path:
    """Write allocation results to CSV."""

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    allocation_dataframe(results).to_csv(output, index=False)
    return output
