"""Document-level registry for candidate evidence and source documents."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Iterable

import pandas as pd

from app.ingest.evidence import extract_evidence_records
from app.ingest.pdf import ingest_pdf_evidence
from app.models.domain import EvidenceRecord, EvidenceRegistryRow, SourceDocument


class EvidenceRegistry:
    """Traceable catalog joining candidate evidence to source documents."""

    def __init__(
        self,
        documents: Iterable[SourceDocument],
        records: Iterable[EvidenceRecord],
    ) -> None:
        self.documents = list(documents)
        self.records = list(records)
        self._documents_by_id = {document.document_id: document for document in self.documents}
        missing = {record.document_id for record in self.records} - self._documents_by_id.keys()
        if missing:
            raise ValueError(f"evidence records reference unknown document IDs: {sorted(missing)}")
        self.rows = [self._join(record) for record in self.records]

    def lookup_by_isin(self, isin: str) -> list[EvidenceRegistryRow]:
        normalized = isin.strip().upper()
        return [row for row in self.rows if row.isin == normalized]

    def lookup_by_document(self, document: str | Path) -> list[EvidenceRegistryRow]:
        query = str(document)
        return [
            row
            for row in self.rows
            if row.document_id == query or str(row.document_path) == query or row.document_filename == query
        ]

    def lookup_by_investor_folder(self, investor_folder: str) -> list[EvidenceRegistryRow]:
        normalized = investor_folder.strip().casefold()
        return [row for row in self.rows if row.investor_folder and row.investor_folder.casefold() == normalized]

    def lookup_by_claimant(self, claimant: str) -> list[EvidenceRegistryRow]:
        normalized = claimant.strip().casefold()
        return [row for row in self.rows if row.claimant_name and row.claimant_name.casefold() == normalized]

    def _join(self, record: EvidenceRecord) -> EvidenceRegistryRow:
        document = self._documents_by_id[record.document_id]
        return EvidenceRegistryRow(
            **record.model_dump(),
            document_path=document.path,
            document_filename=document.filename,
            document_type=document.document_type,
            investor_folder=document.investor_folder,
        )


def build_pdf_evidence_registry(source_dir: str | Path) -> EvidenceRegistry:
    """Build the registry from PDF inventory and deterministic extraction."""

    pdf_result = ingest_pdf_evidence(source_dir)
    evidence_result = extract_evidence_records(pdf_result.pages)
    return EvidenceRegistry(pdf_result.documents, evidence_result.records)


def registry_to_dataframe(registry: EvidenceRegistry) -> pd.DataFrame:
    return pd.DataFrame([row.model_dump(mode="json") for row in registry.rows])


def write_registry_csv(registry: EvidenceRegistry, output_path: str | Path) -> Path:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    registry_to_dataframe(registry).to_csv(output, index=False)
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the document-level evidence registry.")
    parser.add_argument("source_dir", type=Path)
    parser.add_argument("--output", type=Path, default=Path("outputs/evidence_registry.csv"))
    args = parser.parse_args()

    registry = build_pdf_evidence_registry(args.source_dir)
    write_registry_csv(registry, args.output)
    print(f"Registered {len(registry.documents)} source documents and {len(registry.rows)} evidence records.")
    print(f"Wrote {args.output}.")


if __name__ == "__main__":
    main()
