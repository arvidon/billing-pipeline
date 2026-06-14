from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

from app.models.domain import MatchStatus, ReconciliationBatchResult, ReconciliationResult
from app.reconcile.reporting import (
    REPORTING_COLUMNS,
    reconciliation_dataframe,
    reconciliation_summary,
    write_reconciliation_csv,
)


def make_result(
    *,
    reconciliation_id: str = "rec-1",
    status: MatchStatus = MatchStatus.EXACT_MATCH,
    evidence_amount: Decimal | None = Decimal("1000000"),
) -> ReconciliationResult:
    return ReconciliationResult(
        reconciliation_id=reconciliation_id,
        summary_claimant_name="Example Fund",
        summary_isin="XS1076957700",
        summary_nominal_amount=Decimal("1000000"),
        evidence_id="evidence-1" if evidence_amount is not None else None,
        evidence_claimant_name="Example Fund",
        evidence_isin="XS1076957700" if evidence_amount is not None else None,
        evidence_nominal_amount=evidence_amount,
        match_status=status,
        amount_difference=Decimal("0") if evidence_amount is not None else None,
        confidence=Decimal("1") if status == MatchStatus.EXACT_MATCH else Decimal("0"),
    )


def test_reconciliation_dataframe_uses_reporting_columns():
    frame = reconciliation_dataframe([make_result()])

    assert list(frame.columns) == REPORTING_COLUMNS
    assert frame.loc[0, "claimant_name"] == "Example Fund"
    assert frame.loc[0, "isin"] == "XS1076957700"
    assert frame.loc[0, "summary_amount"] == Decimal("1000000")


def test_reconciliation_dataframe_accepts_batch_result():
    batch = ReconciliationBatchResult(
        total_summary_records=1,
        matched_records=1,
        unmatched_records=0,
        results=[make_result()],
    )

    frame = reconciliation_dataframe(batch)

    assert len(frame) == 1
    assert frame.loc[0, "match_status"] == "exact_match"


def test_reconciliation_summary_counts_statuses_and_total():
    summary = reconciliation_summary(
        [
            make_result(status=MatchStatus.EXACT_MATCH),
            make_result(reconciliation_id="rec-2", status=MatchStatus.NO_MATCH, evidence_amount=None),
        ]
    )

    assert summary["total"] == 2
    assert summary["exact_match"] == 1
    assert summary["no_match"] == 1
    assert summary["close_match"] == 0


def test_write_reconciliation_csv():
    with TemporaryDirectory() as tmpdir:
        output = write_reconciliation_csv([make_result()], Path(tmpdir) / "report.csv")

        assert output.exists()
        assert "claimant_name" in output.read_text()
        assert "exact_match" in output.read_text()
