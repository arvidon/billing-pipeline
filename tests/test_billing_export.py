from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

from app.billing.export import ALLOCATION_EXPORT_COLUMNS, allocation_dataframe, write_allocation_csv
from app.models.domain import AllocationResult


def test_allocation_dataframe_uses_export_columns():
    frame = allocation_dataframe(
        [
            AllocationResult(
                claimant="Alpha Fund",
                verified_holdings=Decimal("400"),
                ownership_percentage=Decimal("40"),
                allocated_fee=Decimal("1000"),
            )
        ]
    )

    assert list(frame.columns) == ALLOCATION_EXPORT_COLUMNS
    assert frame.loc[0, "claimant_name"] == "Alpha Fund"
    assert frame.loc[0, "verified_holdings"] == Decimal("400")


def test_write_allocation_csv_is_csv_only():
    with TemporaryDirectory() as tmpdir:
        output = write_allocation_csv(
            [
                AllocationResult(
                    claimant="Alpha Fund",
                    verified_holdings=Decimal("400"),
                    ownership_percentage=Decimal("40"),
                    allocated_fee=Decimal("1000"),
                )
            ],
            Path(tmpdir) / "allocation_results.csv",
        )

        text = output.read_text()
        assert output.suffix == ".csv"
        assert "claimant_name,verified_holdings,ownership_percentage,allocated_fee" in text
        assert "Alpha Fund" in text
