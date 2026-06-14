from datetime import date
from decimal import Decimal
from pathlib import Path

from app.ingest.evidence import (
    classify_dates,
    entity_attribution_report_dataframe,
    extract_currencies,
    extract_dates,
    extract_evidence_records,
    extract_isins,
    extract_nominal_amounts,
)
from app.models.domain import ClaimantAttributionMethod, PdfPageExtraction


PAGE = PdfPageExtraction(
    document_id="document-123",
    document_path=Path("data/extracted/Example/evidence.pdf"),
    investor_folder="Example",
    page_number=4,
    text_char_count=105,
    needs_ocr=False,
    extracted_isins=["XS1076957700"],
    text_sample="",
    extracted_text="As of 28 Mar 2023, account held XS1076957700 22,688,000.00 USD nominal.",
)


def test_isin_extraction():
    assert extract_isins(PAGE.extracted_text) == ["XS1076957700"]


def test_currency_extraction():
    assert extract_currencies(PAGE.extracted_text) == ["USD"]


def test_amount_extraction():
    assert Decimal("22688000.00") in extract_nominal_amounts(PAGE.extracted_text)


def test_date_extraction():
    assert extract_dates(PAGE.extracted_text) == [date(2023, 3, 28)]


def test_evidence_record_retains_provenance_and_snippet():
    result = extract_evidence_records([PAGE])
    record = next(record for record in result.records if record.nominal_amount == Decimal("22688000.00"))

    assert result.record_count == 1
    assert record.evidence_id
    assert record.document_id == "document-123"
    assert record.source_type == "pdf"
    assert record.source_page == 4
    assert record.source_cell is None
    assert record.client_name == "Example"
    assert record.claimant_name == "Example"
    assert record.claimant_attribution_method == ClaimantAttributionMethod.INHERITED_FROM_INVESTOR_FOLDER
    assert record.isin == "XS1076957700"
    assert record.currency == "USD"
    assert record.as_of_date == date(2023, 3, 28)
    assert PAGE.extracted_text in record.evidence_text
    assert record.confidence == Decimal("1.0")


def test_entity_attribution_report_records_folder_inheritance():
    result = extract_evidence_records([PAGE])
    frame = entity_attribution_report_dataframe(result.records)

    assert list(frame.columns) == [
        "evidence_id",
        "investor_folder",
        "original_claimant",
        "attributed_claimant",
        "attribution_method",
    ]
    assert frame.loc[0, "investor_folder"] == "Example"
    assert frame.loc[0, "original_claimant"] == ""
    assert frame.loc[0, "attributed_claimant"] == "Example"
    assert frame.loc[0, "attribution_method"] == "inherited_from_investor_folder"


def test_rejects_postal_code_and_event_id_amounts():
    page = PAGE.model_copy(
        update={
            "extracted_text": (
                "PO Box 309 Grand Cayman KY1-1104. Event ID 81523009. "
                "Position XS1076957700 nominal 2,290,000 USD as of 28 Mar 2023."
            )
        }
    )

    result = extract_evidence_records([page])

    assert result.records[0].nominal_amount == Decimal("2290000")
    assert {item.candidate_amount for item in result.rejected_amounts} >= {
        Decimal("1104"),
        Decimal("81523009"),
    }


def test_maturity_date_is_detected_but_not_populated():
    page = PAGE.model_copy(
        update={"extracted_text": "Maturity Date 29 Dec 2049 ISIN XS1076957700 Principal Amount USD 2,000,000."}
    )

    result = extract_evidence_records([page])

    assert result.records[0].as_of_date is None
    assert result.records[0].filing_date is None
    assert result.records[0].transaction_date is None
    assert any(item.date_type == "maturity_date" for item in result.date_classifications)


def test_duplicate_candidates_are_flagged_not_deleted():
    second_page = PAGE.model_copy(
        update={
            "document_id": "document-456",
            "document_path": Path("data/extracted/Example/evidence.pdf"),
        }
    )

    result = extract_evidence_records([PAGE, second_page])

    assert result.record_count == 2
    assert len(result.duplicate_candidates) == 2


def test_embedded_account_identifier_is_not_used_as_amount():
    page = PAGE.model_copy(
        update={
            "extracted_text": (
                "Product ID XS1076957700 Pay Date Mar 22 2023 "
                "002606879-06 Shares to be Removed Quantity 9,962,000 USD"
            )
        }
    )

    result = extract_evidence_records([page])

    assert result.records[0].nominal_amount == Decimal("9962000")
    assert any("embedded_identifier" in item.rejection_reasons for item in result.rejected_amounts)
