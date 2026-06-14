from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

from app.models.domain import EvidenceRecord, MatchStatus, SourceType, SummaryHolding
from app.reconcile.matcher import reconcile_holdings, write_reconciliation_results_csv
from app.reconcile.normalization import normalize_evidence_records, normalize_summary_holdings


def make_summary(
    *,
    subfund_name: str = "Example Fund LP",
    isin: str = "XS1076957700",
    amount: Decimal = Decimal("1000000"),
    row: int = 12,
) -> SummaryHolding:
    return SummaryHolding(
        client_name="Example",
        fee_entity="Example Fee Entity LP",
        client_number="1",
        include_in_fee_splitting=True,
        claimant_name=None,
        subfund_name=subfund_name,
        security_label=isin,
        primary_isin=isin,
        security_isins=[isin],
        currency="USD",
        nominal_amount=amount,
        source_workbook=Path("summary.xlsx"),
        source_sheet="Sheet1",
        source_row=row,
        source_column=14,
        source_type=SourceType.EXCEL,
    )


def make_evidence(
    *,
    evidence_id: str = "evidence-1",
    claimant_name: str = "Example Fund L.P.",
    isin: str = "XS1076957700",
    amount: Decimal | None = Decimal("1000000"),
) -> EvidenceRecord:
    return EvidenceRecord(
        evidence_id=evidence_id,
        document_id="document-1",
        source_type=SourceType.PDF,
        source_page=1,
        claimant_name=claimant_name,
        isin=isin,
        currency="USD",
        nominal_amount=amount,
        evidence_text="Example evidence text",
        confidence=Decimal("1"),
        extraction_method="test",
    )


def test_reconcile_exact_match_on_normalized_claimant_and_isin():
    batch = reconcile_normalized([make_summary()], [make_evidence()])

    assert batch.total_summary_records == 1
    assert batch.matched_records == 1
    assert batch.unmatched_records == 0
    assert batch.results[0].match_status == MatchStatus.EXACT_MATCH
    assert batch.results[0].amount_difference == Decimal("0")


def test_reconcile_close_match_within_one_percent():
    batch = reconcile_normalized(
        [make_summary(amount=Decimal("1000000"))],
        [make_evidence(amount=Decimal("990001"))],
    )

    result = batch.results[0]
    assert result.match_status == MatchStatus.CLOSE_MATCH
    assert result.amount_difference == Decimal("9999")


def test_reconcile_isin_only_match_when_amount_difference_exceeds_one_percent():
    batch = reconcile_normalized(
        [make_summary(amount=Decimal("1000000"))],
        [make_evidence(amount=Decimal("900000"))],
    )

    result = batch.results[0]
    assert result.match_status == MatchStatus.ISIN_ONLY_MATCH
    assert result.amount_difference == Decimal("100000")


def test_reconcile_multiple_candidates():
    batch = reconcile_normalized(
        [make_summary()],
        [
            make_evidence(evidence_id="evidence-1", amount=Decimal("1000000")),
            make_evidence(evidence_id="evidence-2", amount=Decimal("1000000")),
        ],
    )

    result = batch.results[0]
    assert result.match_status == MatchStatus.MULTIPLE_CANDIDATES
    assert result.confidence == Decimal("0.50")


def test_reconcile_no_match_when_claimant_or_isin_missing():
    batch = reconcile_normalized(
        [make_summary(subfund_name="Different Fund LP")],
        [make_evidence(claimant_name="Example Fund LP")],
    )

    result = batch.results[0]
    assert result.match_status == MatchStatus.NO_MATCH
    assert result.evidence_id is None
    assert batch.matched_records == 0
    assert batch.unmatched_records == 1


def test_write_reconciliation_results_csv():
    batch = reconcile_normalized([make_summary()], [make_evidence()])
    with TemporaryDirectory() as tmpdir:
        output = write_reconciliation_results_csv(batch, Path(tmpdir) / "reconciliation_results.csv")

        assert output.exists()
        assert "exact_match" in output.read_text()


def test_reconcile_succeeds_after_external_normalization():
    batch = reconcile_normalized(
        [make_summary(subfund_name="ABC Fund LP")],
        [make_evidence(claimant_name="ABC Fund L.P.")],
    )

    assert batch.results[0].match_status == MatchStatus.EXACT_MATCH


def test_reconcile_rejects_raw_inputs_when_normalization_is_skipped():
    try:
        reconcile_holdings([make_summary(subfund_name="ABC Fund LP")], normalize_evidence_records([make_evidence()]))
    except TypeError as error:
        assert "NormalizedSummaryHolding" in str(error)
    else:
        raise AssertionError("raw summary holdings should be rejected")

    try:
        reconcile_holdings(normalize_summary_holdings([make_summary()]), [make_evidence(claimant_name="ABC Fund L.P.")])
    except TypeError as error:
        assert "NormalizedEvidenceRecord" in str(error)
    else:
        raise AssertionError("raw evidence records should be rejected")


def reconcile_normalized(summaries: list[SummaryHolding], evidence: list[EvidenceRecord]):
    return reconcile_holdings(normalize_summary_holdings(summaries), normalize_evidence_records(evidence))
