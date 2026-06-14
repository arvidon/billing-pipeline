"""Excel ingestion for pseudonymised holdings summaries."""

from __future__ import annotations

import argparse
import re
from decimal import Decimal
from pathlib import Path
from typing import Iterable

import pandas as pd

from app.models.domain import ExcelIngestResult, SummaryHolding, parse_bool, parse_optional_date


ISIN_RE = re.compile(r"\b[A-Z]{2}[A-Z0-9]{9}\d\b")

CLIENT_FIELD_NAMES = {
    "Client Name",
    "Fee entity",
    "Client number",
    "Include in fee splitting table?",
    "Filing date",
}


def ingest_summary_workbook(
    workbook_path: str | Path,
    *,
    sheet_name: str | None = None,
    include_zero_holdings: bool = False,
) -> ExcelIngestResult:
    """Parse a holdings summary workbook into normalized holding rows.

    The current workbook stores bondholding amounts in a wide format: one row per
    claimant/subfund and one column per bond. ISIN and currency metadata live in
    rows above the main header. This function converts that structure into one
    record per claimant/subfund/security amount.
    """

    workbook = Path(workbook_path)
    xls = pd.ExcelFile(workbook)
    selected_sheet = sheet_name or xls.sheet_names[0]
    frame = pd.read_excel(workbook, sheet_name=selected_sheet, header=None)

    header_idx = _find_header_row(frame)
    isin_idx = _find_nearest_metadata_row(frame, header_idx, ISIN_RE)
    currency_idx = _find_currency_row(frame, header_idx)

    header = frame.iloc[header_idx]
    holding_columns = _find_holding_columns(frame, header_idx, isin_idx, currency_idx)
    rows = []

    for row_idx in range(header_idx + 1, len(frame)):
        row = frame.iloc[row_idx]
        if _is_note_or_empty_row(row):
            continue

        client_name = _clean_cell(row[_column_index(header, "Client Name")])
        fee_entity = _clean_cell(row[_column_index(header, "Fee entity")])
        if not client_name or not fee_entity:
            continue

        client_number = _clean_cell(row[_column_index(header, "Client number")]) or None
        include_value = row[_column_index(header, "Include in fee splitting table?")]
        filing_date = parse_optional_date(_none_if_blank(row[_column_index(header, "Filing date")]))
        claimant_name = _clean_cell(row[_column_index(header, "Claimant")]) or None
        subfund_name = _clean_cell(row[_column_index(header, "Name")]) or claimant_name

        for col_idx in holding_columns:
            amount = _parse_decimal(row[col_idx])
            if amount is None:
                continue
            if amount == 0 and not include_zero_holdings:
                continue

            security_label = _clean_cell(frame.iat[isin_idx, col_idx])
            isins = extract_isins(security_label)
            if not isins:
                continue

            rows.append(
                SummaryHolding(
                    client_name=client_name,
                    fee_entity=fee_entity,
                    client_number=client_number,
                    include_in_fee_splitting=parse_bool(include_value),
                    filing_date=filing_date,
                    claimant_name=claimant_name,
                    subfund_name=subfund_name,
                    security_label=security_label,
                    primary_isin=isins[0],
                    security_isins=isins,
                    currency=_clean_cell(frame.iat[currency_idx, col_idx]),
                    nominal_amount=amount,
                    source_workbook=workbook,
                    source_sheet=selected_sheet,
                    source_row=row_idx + 1,
                    source_column=col_idx + 1,
                )
            )

    return ExcelIngestResult(
        source_workbook=workbook,
        source_sheet=selected_sheet,
        header_row=header_idx + 1,
        metadata_rows={"isin": isin_idx + 1, "currency": currency_idx + 1},
        holding_count=len(rows),
        holdings=rows,
    )


def extract_isins(value: object) -> list[str]:
    """Return all ISINs found in a metadata cell."""

    return ISIN_RE.findall(str(value).upper())


def holdings_to_dataframe(holdings: Iterable[SummaryHolding]) -> pd.DataFrame:
    """Convert normalized holdings into a flat dataframe for CSV/XLSX export."""

    return pd.DataFrame([holding.model_dump(mode="json") for holding in holdings])


def write_holdings_csv(holdings: Iterable[SummaryHolding], output_path: str | Path) -> Path:
    """Write normalized holdings to CSV."""

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    holdings_to_dataframe(holdings).to_csv(output, index=False)
    return output


def _find_header_row(frame: pd.DataFrame) -> int:
    for idx, row in frame.iterrows():
        values = {_clean_cell(value) for value in row}
        if CLIENT_FIELD_NAMES.issubset(values):
            return int(idx)
    raise ValueError("could not find holdings table header row")


def _find_nearest_metadata_row(frame: pd.DataFrame, header_idx: int, pattern: re.Pattern[str]) -> int:
    for idx in range(header_idx - 1, -1, -1):
        row_text = " ".join(_clean_cell(value) for value in frame.iloc[idx])
        if pattern.search(row_text.upper()):
            return idx
    raise ValueError("could not find ISIN metadata row")


def _find_currency_row(frame: pd.DataFrame, header_idx: int) -> int:
    currency_pattern = re.compile(r"^[A-Z]{3}$")
    best_idx = None
    best_count = 0
    for idx in range(header_idx - 1, -1, -1):
        count = sum(1 for value in frame.iloc[idx] if currency_pattern.fullmatch(_clean_cell(value).upper()))
        if count > best_count:
            best_idx = idx
            best_count = count
    if best_idx is None or best_count == 0:
        raise ValueError("could not find currency metadata row")
    return int(best_idx)


def _find_holding_columns(
    frame: pd.DataFrame,
    header_idx: int,
    isin_idx: int,
    currency_idx: int,
) -> list[int]:
    columns = []
    for col_idx in range(frame.shape[1]):
        header_value = _clean_cell(frame.iat[header_idx, col_idx])
        security_label = _clean_cell(frame.iat[isin_idx, col_idx])
        currency = _clean_cell(frame.iat[currency_idx, col_idx])
        if (
            header_value == "Nominal value of bonds held"
            and extract_isins(security_label)
            and re.fullmatch(r"[A-Za-z]{3}", currency)
        ):
            columns.append(col_idx)
    if not columns:
        raise ValueError("could not find nominal holding columns")
    return columns


def _column_index(header: pd.Series, name: str) -> int:
    for idx, value in header.items():
        if _clean_cell(value) == name:
            return int(idx)
    raise ValueError(f"could not find required column: {name}")


def _is_note_or_empty_row(row: pd.Series) -> bool:
    values = [_clean_cell(value) for value in row if _clean_cell(value)]
    return not values or values[0].startswith("Notes:")


def _parse_decimal(value: object) -> Decimal | None:
    value = _none_if_blank(value)
    if value is None:
        return None
    if pd.isna(value):
        return None
    if isinstance(value, str):
        normalized = value.replace(",", "").strip()
    else:
        normalized = str(value)
    if not normalized:
        return None
    return Decimal(normalized)


def _none_if_blank(value: object) -> object | None:
    if value is None:
        return None
    if pd.isna(value):
        return None
    if isinstance(value, str) and not value.strip():
        return None
    return value


def _clean_cell(value: object) -> str:
    value = _none_if_blank(value)
    if value is None:
        return ""
    return " ".join(str(value).replace("\xa0", " ").split())


def main() -> None:
    parser = argparse.ArgumentParser(description="Normalize a holdings summary workbook.")
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--output", type=Path, default=Path("outputs/normalized_summary_holdings.csv"))
    parser.add_argument("--include-zero-holdings", action="store_true")
    args = parser.parse_args()

    result = ingest_summary_workbook(args.workbook, include_zero_holdings=args.include_zero_holdings)
    write_holdings_csv(result.holdings, args.output)
    print(f"Parsed {result.holding_count} holdings from {result.source_sheet}.")
    print(f"Wrote {args.output}.")


if __name__ == "__main__":
    main()
