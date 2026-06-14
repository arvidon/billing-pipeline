"""Deterministic entity and identifier normalization before reconciliation."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Iterable

from app.models.domain import (
    EvidenceRecord,
    NormalizedEvidenceRecord,
    NormalizedSummaryHolding,
    SummaryHolding,
)


LEGAL_SUFFIX_RE = re.compile(r"\b(?:L\s*P|LTD|LIMITED|LLC|PLC|INC)\b", re.IGNORECASE)
PUNCTUATION_RE = re.compile(r"[^\w\s]")
WHITESPACE_RE = re.compile(r"\s+")


def normalize_summary_holding(holding: SummaryHolding) -> NormalizedSummaryHolding:
    """Return a normalized copy of one summary holding."""

    data = holding.model_dump()
    return NormalizedSummaryHolding(
        **{
            **data,
            "client_name": normalize_name(holding.client_name),
            "fee_entity": normalize_name(holding.fee_entity),
            "claimant_name": normalize_optional_name(holding.claimant_name),
            "subfund_name": normalize_optional_name(holding.subfund_name),
            "primary_isin": normalize_isin(holding.primary_isin),
            "security_isins": [normalize_isin(isin) for isin in holding.security_isins],
            "currency": normalize_currency(holding.currency),
            "original_client_name": holding.client_name,
            "original_fee_entity": holding.fee_entity,
            "original_claimant_name": holding.claimant_name,
            "original_subfund_name": holding.subfund_name,
            "original_primary_isin": holding.primary_isin,
            "original_security_isins": list(holding.security_isins),
            "original_currency": holding.currency,
        }
    )


def normalize_evidence_record(record: EvidenceRecord) -> NormalizedEvidenceRecord:
    """Return a normalized copy of one evidence record."""

    data = record.model_dump()
    return NormalizedEvidenceRecord(
        **{
            **data,
            "client_name": normalize_optional_name(record.client_name),
            "fee_entity": normalize_optional_name(record.fee_entity),
            "claimant_name": normalize_optional_name(record.claimant_name),
            "subfund_name": normalize_optional_name(record.subfund_name),
            "isin": normalize_optional_isin(record.isin),
            "currency": normalize_optional_currency(record.currency),
            "original_client_name": record.client_name,
            "original_fee_entity": record.fee_entity,
            "original_claimant_name": record.claimant_name,
            "original_subfund_name": record.subfund_name,
            "original_isin": record.isin,
            "original_currency": record.currency,
        }
    )


def normalize_summary_holdings(holdings: Iterable[SummaryHolding]) -> list[NormalizedSummaryHolding]:
    """Normalize a collection of summary holdings."""

    return [normalize_summary_holding(holding) for holding in holdings]


def normalize_evidence_records(records: Iterable[EvidenceRecord]) -> list[NormalizedEvidenceRecord]:
    """Normalize a collection of evidence records."""

    return [normalize_evidence_record(record) for record in records]


def normalize_name(value: str) -> str:
    """Normalize a legal/entity name for deterministic matching."""

    normalized = value.upper().replace("&", " AND ")
    normalized = PUNCTUATION_RE.sub(" ", normalized)
    normalized = LEGAL_SUFFIX_RE.sub(lambda match: match.group(0).replace(" ", ""), normalized)
    normalized = normalized.replace("L P", "LP")
    return WHITESPACE_RE.sub(" ", normalized).strip()


def normalize_optional_name(value: str | None) -> str | None:
    """Normalize an optional legal/entity name."""

    if value is None or not value.strip():
        return None
    return normalize_name(value)


def normalize_isin(value: str) -> str:
    """Normalize an ISIN identifier."""

    return value.strip().upper()


def normalize_optional_isin(value: str | None) -> str | None:
    """Normalize an optional ISIN identifier."""

    if value is None or not value.strip():
        return None
    return normalize_isin(value)


def normalize_currency(value: str) -> str:
    """Normalize a currency code."""

    return value.strip().upper()


def normalize_optional_currency(value: str | None) -> str | None:
    """Normalize an optional currency code."""

    if value is None or not value.strip():
        return None
    return normalize_currency(value)


def write_normalized_entities_csv(
    summary_holdings: Iterable[SummaryHolding],
    evidence_records: Iterable[EvidenceRecord],
    output_path: str | Path,
) -> Path:
    """Write original and normalized entity names for audit."""

    import pandas as pd

    rows: list[dict[str, str]] = []
    for holding in summary_holdings:
        _add_entity(rows, "summary", "client_name", holding.client_name)
        _add_entity(rows, "summary", "claimant_name", holding.claimant_name)
        _add_entity(rows, "summary", "subfund_name", holding.subfund_name)
        _add_entity(rows, "summary", "fee_entity", holding.fee_entity)
    for record in evidence_records:
        _add_entity(rows, "evidence", "client_name", record.client_name)
        _add_entity(rows, "evidence", "claimant_name", record.claimant_name)
        _add_entity(rows, "evidence", "subfund_name", record.subfund_name)
        _add_entity(rows, "evidence", "fee_entity", record.fee_entity)

    frame = pd.DataFrame(rows, columns=["source", "field", "original_name", "normalized_name"])
    if not frame.empty:
        frame = frame.drop_duplicates().sort_values(["field", "normalized_name", "original_name"])
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output, index=False)
    return output


def _add_entity(rows: list[dict[str, str]], source: str, field: str, value: str | None) -> None:
    if value is None or not str(value).strip():
        return
    rows.append(
        {
            "source": source,
            "field": field,
            "original_name": str(value),
            "normalized_name": normalize_name(str(value)),
        }
    )
