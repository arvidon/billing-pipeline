"""Create a verified holding ledger from reconciliation results."""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import Iterable

import pandas as pd

from app.models.domain import MatchStatus, ReconciliationResult, VerifiedHolding


PROMOTABLE_STATUSES = {MatchStatus.EXACT_MATCH, MatchStatus.CLOSE_MATCH}
VERIFIED_HOLDING_COLUMNS = [
    "claimant_name",
    "isin",
    "verified_nominal_amount",
    "evidence_id",
    "reconciliation_id",
    "confidence",
]


def create_verified_holdings(results: Iterable[ReconciliationResult]) -> list[VerifiedHolding]:
    """Promote exact and close reconciliation results into verified holdings."""

    holdings: list[VerifiedHolding] = []
    for result in results:
        if result.match_status not in PROMOTABLE_STATUSES:
            continue
        if result.evidence_id is None or result.evidence_nominal_amount is None:
            continue
        holdings.append(
            VerifiedHolding(
                verified_holding_id=_verified_holding_id(result),
                claimant_name=result.evidence_claimant_name or result.summary_claimant_name or "",
                isin=result.evidence_isin or result.summary_isin,
                verified_nominal_amount=result.evidence_nominal_amount,
                evidence_id=result.evidence_id,
                reconciliation_id=result.reconciliation_id,
                verification_status=result.match_status,
                confidence=result.confidence,
            )
        )
    return holdings


def verified_holdings_dataframe(holdings: Iterable[VerifiedHolding]) -> pd.DataFrame:
    """Return verified holdings as a dataframe."""

    rows = []
    for holding in holdings:
        data = holding.model_dump(mode="json")
        rows.append({column: data[column] for column in VERIFIED_HOLDING_COLUMNS})
    return pd.DataFrame(rows, columns=VERIFIED_HOLDING_COLUMNS)


def write_verified_holdings_csv(holdings: Iterable[VerifiedHolding], output_path: str | Path) -> Path:
    """Write verified holdings to CSV."""

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    verified_holdings_dataframe(holdings).to_csv(output, index=False)
    return output


def _verified_holding_id(result: ReconciliationResult) -> str:
    identity = f"{result.reconciliation_id}|{result.evidence_id}|{result.match_status.value}"
    return str(uuid.uuid5(uuid.NAMESPACE_URL, identity))
