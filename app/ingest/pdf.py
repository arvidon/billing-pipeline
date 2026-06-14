"""PDF evidence ingestion and extractability inventory."""

from __future__ import annotations

import argparse
import uuid
from pathlib import Path
from typing import Iterable

import pandas as pd
from pypdf import PdfReader

from app.ingest.excel import extract_isins
from app.models.domain import DocumentType, PdfIngestResult, PdfPageExtraction, SourceDocument


DEFAULT_OCR_CHAR_THRESHOLD = 25


def ingest_pdf_evidence(
    source_dir: str | Path,
    *,
    ocr_char_threshold: int = DEFAULT_OCR_CHAR_THRESHOLD,
) -> PdfIngestResult:
    """Scan PDF evidence and classify pages by text extraction quality."""

    root = Path(source_dir)
    documents: list[SourceDocument] = []
    pages: list[PdfPageExtraction] = []

    for pdf_path in sorted(root.rglob("*.pdf")):
        investor_folder = _investor_folder(root, pdf_path)
        document_id = _document_id(pdf_path)
        reader = PdfReader(str(pdf_path))
        documents.append(
            SourceDocument(
                document_id=document_id,
                path=pdf_path,
                filename=pdf_path.name,
                document_type=DocumentType.PDF,
                investor_folder=investor_folder,
                page_count=len(reader.pages),
            )
        )

        for page_idx, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            clean_text = _clean_text(text)
            pages.append(
                PdfPageExtraction(
                    document_id=document_id,
                    document_path=pdf_path,
                    investor_folder=investor_folder,
                    page_number=page_idx,
                    text_char_count=len(clean_text),
                    needs_ocr=len(clean_text) < ocr_char_threshold,
                    extracted_isins=extract_isins(clean_text),
                    text_sample=clean_text[:300],
                    extracted_text=clean_text,
                )
            )

    return PdfIngestResult(
        source_dir=root,
        document_count=len(documents),
        page_count=len(pages),
        ocr_candidate_count=sum(1 for page in pages if page.needs_ocr),
        documents=documents,
        pages=pages,
    )


def pdf_pages_to_dataframe(pages: Iterable[PdfPageExtraction]) -> pd.DataFrame:
    """Convert page-level PDF extraction results into a dataframe."""

    return pd.DataFrame([page.model_dump(mode="json") for page in pages])


def write_pdf_inventory_csv(result: PdfIngestResult, output_path: str | Path) -> Path:
    """Write a page-level PDF extraction inventory to CSV."""

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    pdf_pages_to_dataframe(result.pages).to_csv(output, index=False)
    return output


def _investor_folder(root: Path, path: Path) -> str | None:
    try:
        relative = path.relative_to(root)
    except ValueError:
        return None
    return relative.parts[0] if len(relative.parts) > 1 else None


def _clean_text(text: str) -> str:
    return " ".join(text.replace("\xa0", " ").split())


def _document_id(path: Path) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, path.as_posix()))


def main() -> None:
    parser = argparse.ArgumentParser(description="Inventory PDF evidence extraction quality.")
    parser.add_argument("source_dir", type=Path)
    parser.add_argument("--output", type=Path, default=Path("outputs/pdf_evidence_inventory.csv"))
    parser.add_argument("--ocr-char-threshold", type=int, default=DEFAULT_OCR_CHAR_THRESHOLD)
    args = parser.parse_args()

    result = ingest_pdf_evidence(args.source_dir, ocr_char_threshold=args.ocr_char_threshold)
    write_pdf_inventory_csv(result, args.output)
    print(f"Scanned {result.document_count} PDFs and {result.page_count} pages.")
    print(f"Flagged {result.ocr_candidate_count} pages as OCR candidates.")
    print(f"Wrote {args.output}.")


if __name__ == "__main__":
    main()
