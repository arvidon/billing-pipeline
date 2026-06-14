from decimal import Decimal

from pydantic import ValidationError

from app.models.domain import MatchStatus, ReconciliationBatchResult, ReconciliationResult


def test_match_status_values_are_stable():
    assert MatchStatus.EXACT_MATCH == "exact_match"
    assert MatchStatus.CLOSE_MATCH == "close_match"
    assert MatchStatus.ISIN_ONLY_MATCH == "isin_only_match"
    assert MatchStatus.MULTIPLE_CANDIDATES == "multiple_candidates"
    assert MatchStatus.NO_MATCH == "no_match"


def test_reconciliation_result_accepts_exact_match():
    result = ReconciliationResult(
        reconciliation_id="rec-1",
        summary_claimant_name="Example Fund LP",
        summary_isin="xs1076957700",
        summary_nominal_amount=Decimal("2290000"),
        evidence_id="evidence-1",
        evidence_claimant_name="Example Fund L.P.",
        evidence_isin="XS1076957700",
        evidence_nominal_amount=Decimal("2290000"),
        match_status=MatchStatus.EXACT_MATCH,
        amount_difference=Decimal("0"),
        confidence=Decimal("1"),
        notes="Exact deterministic comparison.",
    )

    assert result.summary_isin == "XS1076957700"
    assert result.evidence_isin == "XS1076957700"
    assert result.match_status == MatchStatus.EXACT_MATCH
    assert result.amount_difference == Decimal("0")


def test_reconciliation_result_accepts_no_match_without_evidence_fields():
    result = ReconciliationResult(
        reconciliation_id="rec-2",
        summary_claimant_name="Missing Fund",
        summary_isin="US225401AJ72",
        summary_nominal_amount=Decimal("1159000"),
        evidence_id=None,
        evidence_claimant_name=None,
        evidence_isin=None,
        evidence_nominal_amount=None,
        match_status=MatchStatus.NO_MATCH,
        amount_difference=None,
        confidence=Decimal("0"),
        notes="No candidate evidence found.",
    )

    assert result.match_status == MatchStatus.NO_MATCH
    assert result.evidence_id is None
    assert result.evidence_nominal_amount is None


def test_reconciliation_result_validates_isin_amount_and_confidence():
    try:
        ReconciliationResult(
            reconciliation_id="rec-bad",
            summary_claimant_name="Bad Fund",
            summary_isin="not-an-isin",
            summary_nominal_amount=Decimal("-1"),
            match_status=MatchStatus.CLOSE_MATCH,
            confidence=Decimal("1.5"),
        )
    except ValidationError as exc:
        message = str(exc)
        assert "invalid summary ISIN" in message
        assert "nominal amount cannot be negative" in message
        assert "confidence must be between 0 and 1" in message
    else:
        raise AssertionError("Expected validation error")


def test_reconciliation_batch_result_groups_results():
    result = ReconciliationResult(
        reconciliation_id="rec-1",
        summary_claimant_name="Example Fund",
        summary_isin="XS1076957700",
        summary_nominal_amount=Decimal("2290000"),
        evidence_id="evidence-1",
        evidence_claimant_name="Example Fund",
        evidence_isin="XS1076957700",
        evidence_nominal_amount=Decimal("2290000"),
        match_status=MatchStatus.EXACT_MATCH,
        amount_difference=Decimal("0"),
        confidence=Decimal("1"),
    )

    batch = ReconciliationBatchResult(
        total_summary_records=1,
        matched_records=1,
        unmatched_records=0,
        results=[result],
    )

    assert batch.total_summary_records == 1
    assert batch.matched_records == 1
    assert batch.unmatched_records == 0
    assert batch.results == [result]
