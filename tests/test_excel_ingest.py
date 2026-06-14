from decimal import Decimal
from pathlib import Path

from app.ingest.excel import extract_isins, ingest_summary_workbook


WORKBOOK = Path("data/raw/pseudonymised holdings only.xlsx")


def test_extract_isins_from_multiline_security_label():
    label = "US22546DAB29 (144A)\nXS0989394589 (Reg S)"

    assert extract_isins(label) == ["US22546DAB29", "XS0989394589"]


def test_ingest_summary_workbook_detects_layout_and_nonzero_holdings():
    result = ingest_summary_workbook(WORKBOOK)

    assert result.source_sheet == "Sheet1"
    assert result.header_row == 11
    assert result.metadata_rows == {"isin": 9, "currency": 10}
    assert result.holding_count > 0

    first = result.holdings[0]
    assert first.client_name == "Abigail"
    assert first.fee_entity == "Abigail Investors L.P (acting on behalf of client managed funds)"
    assert first.subfund_name == "Gail CCF Cayman Securities Ltd"
    assert first.primary_isin == "US225436AA21"
    assert first.security_isins == ["US225436AA21", "XS1076957700"]
    assert first.currency == "USD"
    assert first.nominal_amount == Decimal("2290000")
    assert first.source_row == 12
    assert first.source_column == 14


def test_ingest_summary_workbook_can_include_zero_holdings():
    nonzero_result = ingest_summary_workbook(WORKBOOK)
    all_result = ingest_summary_workbook(WORKBOOK, include_zero_holdings=True)

    assert all_result.holding_count > nonzero_result.holding_count
    assert any(holding.nominal_amount == 0 for holding in all_result.holdings)
