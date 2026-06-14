from pathlib import Path

from app.ingest.registry import EvidenceRegistry
from app.models.domain import DocumentType, EvidenceRecord, SourceDocument


DOCUMENT = SourceDocument(
    document_id="document-1",
    path=Path("data/extracted/Example/evidence.pdf"),
    filename="evidence.pdf",
    document_type=DocumentType.PDF,
    investor_folder="Example",
    page_count=2,
)

RECORD = EvidenceRecord(
    evidence_id="evidence-1",
    document_id="document-1",
    source_page=1,
    client_name="Example",
    claimant_name="Example Claimant",
    isin="XS1076957700",
    currency="USD",
    nominal_amount=1000000,
    evidence_text="Example Claimant held XS1076957700 USD 1,000,000.",
    confidence=1,
    extraction_method="test",
)


def test_registry_joins_document_provenance():
    registry = EvidenceRegistry([DOCUMENT], [RECORD])
    row = registry.rows[0]

    assert row.document_path == DOCUMENT.path
    assert row.document_filename == DOCUMENT.filename
    assert row.investor_folder == "Example"
    assert row.source_page == 1


def test_registry_lookups():
    registry = EvidenceRegistry([DOCUMENT], [RECORD])

    assert registry.lookup_by_isin("xs1076957700")
    assert registry.lookup_by_document("document-1")
    assert registry.lookup_by_document("evidence.pdf")
    assert registry.lookup_by_investor_folder("example")
    assert registry.lookup_by_claimant("example claimant")
