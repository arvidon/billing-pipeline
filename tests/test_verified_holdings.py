from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

from pydantic import ValidationError

from app.models.domain import MatchStatus, ReconciliationResult, VerifiedHolding
from app.reconcile.verified_holdings import (
    VERIFIED_HOLDING_COLUMNS,
    create_verified_holdings,
    verified_holdings_dataframe,
    write_verified_holdings_csv,
)


def make_result(
    *,
    status: MatchStatus,
    evidence_amount: Decimal | None = Decimal("990000"),
    confidence: Decimal = Decimal("0.85"),
) -> ReconciliationResult:
    return ReconciliationResult(
        reconciliation_id=f"rec-{status.value}",
        summary_claimant_name="Summary Fund",
        summary_isin="XS1076957700",
        summary_nominal_amount=Decimal("1000000"),
        evidence_id="evidence-1" if evidence_amount is not None else None,
        evidence_claimant_name="Evidence Fund",
        evidence_isin="XS1076957700" if evidence_amount is not None else None,
        evidence_nominal_amount=evidence_amount,
        match_status=status,
        amount_difference=Decimal("10000") if evidence_amount is not None else None,
        confidence=confidence,
    )


def test_exact_match_creates_verified_holding_using_evidence_amount():
    holdings = create_verified_holdings(
        [make_result(status=MatchStatus.EXACT_MATCH, evidence_amount=Decimal("1000000"), confidence=Decimal("1"))]
    )

    assert len(holdings) == 1
    assert holdings[0].claimant_name == "Evidence Fund"
    assert holdings[0].isin == "XS1076957700"
    assert holdings[0].verified_nominal_amount == Decimal("1000000")
    assert holdings[0].verification_status == MatchStatus.EXACT_MATCH


def test_close_match_creates_verified_holding_using_evidence_amount():
    holdings = create_verified_holdings([make_result(status=MatchStatus.CLOSE_MATCH)])

    assert len(holdings) == 1
    assert holdings[0].verified_nominal_amount == Decimal("990000")
    assert holdings[0].verification_status == MatchStatus.CLOSE_MATCH


def test_no_match_and_multiple_candidates_do_not_create_verified_holdings():
    holdings = create_verified_holdings(
        [
            make_result(status=MatchStatus.NO_MATCH, evidence_amount=None, confidence=Decimal("0")),
            make_result(status=MatchStatus.MULTIPLE_CANDIDATES, confidence=Decimal("0.50")),
        ]
    )

    assert holdings == []


def test_only_exact_and_close_matches_create_verified_holdings():
    holdings = create_verified_holdings(
        [
            make_result(status=MatchStatus.EXACT_MATCH, evidence_amount=Decimal("1000000"), confidence=Decimal("1")),
            make_result(status=MatchStatus.CLOSE_MATCH, evidence_amount=Decimal("990000")),
            make_result(status=MatchStatus.MULTIPLE_CANDIDATES, confidence=Decimal("0.50")),
            make_result(status=MatchStatus.NO_MATCH, evidence_amount=None, confidence=Decimal("0")),
        ]
    )

    assert [holding.verification_status for holding in holdings] == [
        MatchStatus.EXACT_MATCH,
        MatchStatus.CLOSE_MATCH,
    ]


def test_verified_holding_model_rejects_non_promotable_status():
    try:
        VerifiedHolding(
            verified_holding_id="vh-1",
            claimant_name="Example",
            isin="XS1076957700",
            verified_nominal_amount=Decimal("1000000"),
            evidence_id="evidence-1",
            reconciliation_id="rec-1",
            verification_status=MatchStatus.NO_MATCH,
            confidence=Decimal("0"),
        )
    except ValidationError as exc:
        assert "verified holdings can only use exact_match or close_match status" in str(exc)
    else:
        raise AssertionError("Expected validation error")


def test_verified_holdings_dataframe_and_csv_writer():
    holdings = create_verified_holdings([make_result(status=MatchStatus.CLOSE_MATCH)])
    frame = verified_holdings_dataframe(holdings)

    assert list(frame.columns) == VERIFIED_HOLDING_COLUMNS

    with TemporaryDirectory() as tmpdir:
        output = write_verified_holdings_csv(holdings, Path(tmpdir) / "verified_holdings.csv")

        assert output.exists()
        text = output.read_text()
        assert text.startswith("claimant_name,isin,verified_nominal_amount,evidence_id,reconciliation_id,confidence")
        assert "Evidence Fund" in text
        assert "verification_status" not in text
