from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

from app.billing.allocation import allocate_pro_rata, allocation_dataframe, write_allocation_csv
from app.models.domain import MatchStatus, VerifiedHolding


def make_holding(
    *,
    claimant_name: str,
    amount: Decimal,
    holding_id: str,
) -> VerifiedHolding:
    return VerifiedHolding(
        verified_holding_id=holding_id,
        claimant_name=claimant_name,
        isin="XS1076957700",
        verified_nominal_amount=amount,
        evidence_id=f"evidence-{holding_id}",
        reconciliation_id=f"rec-{holding_id}",
        verification_status=MatchStatus.EXACT_MATCH,
        confidence=Decimal("1"),
    )


def test_allocate_pro_rata_aggregates_holdings_by_claimant():
    results = allocate_pro_rata(
        [
            make_holding(claimant_name="Alpha Fund", amount=Decimal("100"), holding_id="1"),
            make_holding(claimant_name="Alpha Fund", amount=Decimal("300"), holding_id="2"),
            make_holding(claimant_name="Beta Fund", amount=Decimal("600"), holding_id="3"),
        ],
        Decimal("1000"),
    )

    by_claimant = {result.claimant: result for result in results}
    assert by_claimant["Alpha Fund"].verified_holdings == Decimal("400")
    assert by_claimant["Alpha Fund"].ownership_percentage == Decimal("40.0")
    assert by_claimant["Alpha Fund"].allocated_fee == Decimal("400.0")
    assert by_claimant["Beta Fund"].verified_holdings == Decimal("600")
    assert by_claimant["Beta Fund"].ownership_percentage == Decimal("60.0")
    assert by_claimant["Beta Fund"].allocated_fee == Decimal("600.0")


def test_allocate_pro_rata_uses_decimal_for_fractional_allocations():
    results = allocate_pro_rata(
        [
            make_holding(claimant_name="Alpha Fund", amount=Decimal("1"), holding_id="1"),
            make_holding(claimant_name="Beta Fund", amount=Decimal("3"), holding_id="2"),
        ],
        Decimal("10"),
    )

    by_claimant = {result.claimant: result for result in results}
    assert by_claimant["Alpha Fund"].ownership_percentage == Decimal("25.00")
    assert by_claimant["Alpha Fund"].allocated_fee == Decimal("2.50")
    assert by_claimant["Beta Fund"].ownership_percentage == Decimal("75.00")
    assert by_claimant["Beta Fund"].allocated_fee == Decimal("7.50")


def test_allocate_pro_rata_rejects_zero_total_holdings():
    try:
        allocate_pro_rata([], Decimal("1000"))
    except ValueError as exc:
        assert "total verified holdings must be greater than zero" in str(exc)
    else:
        raise AssertionError("Expected ValueError")


def test_allocate_pro_rata_rejects_negative_total_fee():
    try:
        allocate_pro_rata(
            [make_holding(claimant_name="Alpha Fund", amount=Decimal("100"), holding_id="1")],
            Decimal("-1"),
        )
    except ValueError as exc:
        assert "total fee amount cannot be negative" in str(exc)
    else:
        raise AssertionError("Expected ValueError")


def test_allocation_dataframe_and_csv_writer():
    results = allocate_pro_rata(
        [make_holding(claimant_name="Alpha Fund", amount=Decimal("100"), holding_id="1")],
        Decimal("50"),
    )
    frame = allocation_dataframe(results)

    assert list(frame.columns) == ["claimant", "verified_holdings", "ownership_percentage", "allocated_fee"]

    with TemporaryDirectory() as tmpdir:
        output = write_allocation_csv(results, Path(tmpdir) / "allocation.csv")

        assert output.exists()
        assert "Alpha Fund" in output.read_text()
