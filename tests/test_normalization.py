from decimal import Decimal
from pathlib import Path

from app.models.domain import EvidenceRecord, SourceType, SummaryHolding
from app.reconcile.normalization import (
    normalize_currency,
    normalize_evidence_record,
    normalize_isin,
    normalize_name,
    normalize_summary_holding,
)


def make_summary() -> SummaryHolding:
    return SummaryHolding(
        client_name="abc   client ltd",
        fee_entity="ABC Fee Entity L.P.",
        client_number="1",
        include_in_fee_splitting=True,
        claimant_name=None,
        subfund_name="ABC Fund LP",
        security_label="xs1076957700",
        primary_isin="xs1076957700",
        security_isins=["xs1076957700"],
        currency="usd",
        nominal_amount=Decimal("1000000"),
        source_workbook=Path("summary.xlsx"),
        source_sheet="Sheet1",
        source_row=12,
        source_column=14,
        source_type=SourceType.EXCEL,
    )


def make_evidence() -> EvidenceRecord:
    return EvidenceRecord(
        evidence_id="evidence-1",
        document_id="document-1",
        source_type=SourceType.PDF,
        source_page=1,
        claimant_name="ABC Fund L.P.",
        isin="xs1076957700",
        currency="usd",
        nominal_amount=Decimal("1000000"),
        evidence_text="ABC Fund L.P. holds USD 1,000,000 XS1076957700",
        confidence=Decimal("1"),
        extraction_method="test",
    )


def test_normalize_name_handles_case_whitespace_punctuation_and_suffixes():
    assert normalize_name("ABC   Fund LP") == "ABC FUND LP"
    assert normalize_name("abc fund l.p.") == "ABC FUND LP"


def test_normalize_identifiers():
    assert normalize_isin(" xs1076957700 ") == "XS1076957700"
    assert normalize_currency(" usd ") == "USD"


def test_normalize_summary_holding_preserves_originals():
    normalized = normalize_summary_holding(make_summary())

    assert normalized.subfund_name == "ABC FUND LP"
    assert normalized.fee_entity == "ABC FEE ENTITY LP"
    assert normalized.primary_isin == "XS1076957700"
    assert normalized.currency == "USD"
    assert normalized.original_subfund_name == "ABC Fund LP"
    assert normalized.original_currency == "USD"


def test_normalize_evidence_record_preserves_originals():
    normalized = normalize_evidence_record(make_evidence())

    assert normalized.claimant_name == "ABC FUND LP"
    assert normalized.isin == "XS1076957700"
    assert normalized.currency == "USD"
    assert normalized.original_claimant_name == "ABC Fund L.P."
    assert normalized.original_currency == "USD"
