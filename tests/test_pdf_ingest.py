from pathlib import Path

from app.ingest.pdf import ingest_pdf_evidence


EVIDENCE_DIR = Path("data/extracted")


def test_pdf_ingest_scans_documents_and_pages():
    result = ingest_pdf_evidence(EVIDENCE_DIR)

    assert result.document_count == 17
    assert result.page_count > result.document_count
    assert result.ocr_candidate_count > 0
    assert result.documents[0].document_type == "pdf"


def test_pdf_ingest_flags_known_mixed_pdf_pages():
    result = ingest_pdf_evidence(EVIDENCE_DIR)
    mixed = [
        page
        for page in result.pages
        if page.document_path.name
        == "Beilage 24.1_HandelsbestÑtigung von DB vom 7. Juni 2023 mit Euroclear BestÑtigung vom 4. April 2023.pdf"
    ]

    assert len(mixed) == 8
    assert [page.needs_ocr for page in mixed] == [False, False, True, True, True, False, True, True]


def test_pdf_ingest_retains_full_page_text_and_provenance():
    result = ingest_pdf_evidence(EVIDENCE_DIR)
    readable = next(page for page in result.pages if page.extracted_isins)

    assert readable.document_id
    assert readable.document_path
    assert readable.page_number > 0
    assert readable.extracted_text
