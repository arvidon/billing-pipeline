"""Core domain models for the claim billing pipeline."""

from __future__ import annotations

import re
from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, field_validator


ISIN_RE = re.compile(r"\b[A-Z]{2}[A-Z0-9]{9}\d\b")


class SourceType(StrEnum):
    EXCEL = "excel"
    PDF = "pdf"
    EMAIL = "email"
    MANUAL = "manual"


class DocumentType(StrEnum):
    PDF = "pdf"
    EXCEL = "excel"
    EMAIL = "email"
    UNKNOWN = "unknown"


class MatchStatus(StrEnum):
    EXACT_MATCH = "exact_match"
    CLOSE_MATCH = "close_match"
    ISIN_ONLY_MATCH = "isin_only_match"
    MULTIPLE_CANDIDATES = "multiple_candidates"
    NO_MATCH = "no_match"


class ClaimantAttributionMethod(StrEnum):
    EXTRACTED_FROM_DOCUMENT = "extracted_from_document"
    INHERITED_FROM_INVESTOR_FOLDER = "inherited_from_investor_folder"
    UNKNOWN = "unknown"


class SourceDocument(BaseModel):
    """An input file discovered in the evidence set."""

    model_config = ConfigDict(str_strip_whitespace=True)

    document_id: str
    path: Path
    filename: str
    document_type: DocumentType
    investor_folder: str | None = None
    page_count: int | None = None


class PdfPageExtraction(BaseModel):
    """Text extraction result for one PDF page."""

    model_config = ConfigDict(str_strip_whitespace=True)

    document_id: str
    document_path: Path
    investor_folder: str | None = None
    page_number: int
    text_char_count: int
    needs_ocr: bool
    extracted_isins: list[str] = Field(default_factory=list)
    text_sample: str = ""
    extracted_text: str = ""


class PdfIngestResult(BaseModel):
    """Structured output from scanning a directory of PDF evidence."""

    source_dir: Path
    document_count: int
    page_count: int
    ocr_candidate_count: int
    documents: list[SourceDocument]
    pages: list[PdfPageExtraction]


class EvidenceRecord(BaseModel):
    """A candidate holding fact extracted from evidence."""

    model_config = ConfigDict(str_strip_whitespace=True)

    evidence_id: str
    document_id: str
    source_type: SourceType = SourceType.PDF
    source_page: int | None = None
    source_cell: str | None = None
    client_name: str | None = None
    fee_entity: str | None = None
    claimant_name: str | None = None
    subfund_name: str | None = None
    isin: str | None = None
    currency: str | None = None
    nominal_amount: Decimal | None = None
    as_of_date: date | None = None
    filing_date: date | None = None
    transaction_date: date | None = None
    evidence_text: str
    confidence: Decimal = Decimal("0.50")
    extraction_method: str
    evidence_fingerprint: str | None = None
    claimant_attribution_method: ClaimantAttributionMethod = ClaimantAttributionMethod.UNKNOWN

    @field_validator("isin")
    @classmethod
    def validate_isin(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip().upper()
        if not ISIN_RE.fullmatch(normalized):
            raise ValueError(f"invalid ISIN: {value}")
        return normalized

    @field_validator("currency")
    @classmethod
    def normalize_optional_currency(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip().upper()
        if len(normalized) != 3:
            raise ValueError("currency must be a three-letter code")
        return normalized

    @field_validator("nominal_amount")
    @classmethod
    def validate_optional_nominal_amount(cls, value: Decimal | None) -> Decimal | None:
        if value is not None and value < 0:
            raise ValueError("nominal amount cannot be negative")
        return value

    @field_validator("confidence")
    @classmethod
    def validate_confidence(cls, value: Decimal) -> Decimal:
        if not Decimal("0") <= value <= Decimal("1"):
            raise ValueError("confidence must be between 0 and 1")
        return value


class NormalizedEvidenceRecord(EvidenceRecord):
    """An evidence record whose match keys and identifiers have been normalized."""

    original_client_name: str | None = None
    original_fee_entity: str | None = None
    original_claimant_name: str | None = None
    original_subfund_name: str | None = None
    original_isin: str | None = None
    original_currency: str | None = None


class EvidenceExtractionResult(BaseModel):
    """Candidate evidence records extracted from source pages."""

    record_count: int
    records: list[EvidenceRecord]
    rejected_amounts: list[RejectedAmountCandidate] = Field(default_factory=list)
    date_classifications: list[DateClassification] = Field(default_factory=list)
    duplicate_candidates: list[DuplicateCandidate] = Field(default_factory=list)


class RejectedAmountCandidate(BaseModel):
    """A numeric candidate rejected by deterministic amount validation."""

    document_id: str
    source_page: int
    isin: str
    candidate_amount: Decimal
    rejection_reasons: list[str]
    evidence_text: str


class DateClassification(BaseModel):
    """A detected date and its contextual classification."""

    document_id: str
    source_page: int
    isin: str
    detected_date: date
    date_type: str
    populated_field: str | None = None
    evidence_text: str


class DuplicateCandidate(BaseModel):
    """A potential duplicate EvidenceRecord retained for later review."""

    duplicate_fingerprint: str
    document_family: str
    evidence_id: str
    document_id: str
    source_page: int | None = None
    isin: str | None = None
    nominal_amount: Decimal | None = None
    evidence_date: date | None = None
    evidence_text: str


class EvidenceRegistryRow(BaseModel):
    """An evidence record joined to its source document metadata."""

    model_config = ConfigDict(str_strip_whitespace=True)

    evidence_id: str
    document_id: str
    document_path: Path
    document_filename: str
    document_type: DocumentType
    investor_folder: str | None = None
    source_type: SourceType
    source_page: int | None = None
    source_cell: str | None = None
    client_name: str | None = None
    fee_entity: str | None = None
    claimant_name: str | None = None
    subfund_name: str | None = None
    isin: str | None = None
    currency: str | None = None
    nominal_amount: Decimal | None = None
    as_of_date: date | None = None
    filing_date: date | None = None
    transaction_date: date | None = None
    evidence_text: str
    confidence: Decimal
    extraction_method: str
    claimant_attribution_method: ClaimantAttributionMethod = ClaimantAttributionMethod.UNKNOWN


class ReconciliationResult(BaseModel):
    """A single unverified reconciliation comparison result."""

    model_config = ConfigDict(str_strip_whitespace=True)

    reconciliation_id: str
    summary_claimant_name: str | None = None
    summary_isin: str
    summary_nominal_amount: Decimal
    evidence_id: str | None = None
    evidence_claimant_name: str | None = None
    evidence_isin: str | None = None
    evidence_nominal_amount: Decimal | None = None
    match_status: MatchStatus
    amount_difference: Decimal | None = None
    confidence: Decimal
    notes: str | None = None

    @field_validator("summary_isin")
    @classmethod
    def validate_summary_isin(cls, value: str) -> str:
        normalized = value.strip().upper()
        if not ISIN_RE.fullmatch(normalized):
            raise ValueError(f"invalid summary ISIN: {value}")
        return normalized

    @field_validator("evidence_isin")
    @classmethod
    def validate_optional_evidence_isin(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip().upper()
        if not ISIN_RE.fullmatch(normalized):
            raise ValueError(f"invalid evidence ISIN: {value}")
        return normalized

    @field_validator("summary_nominal_amount", "evidence_nominal_amount")
    @classmethod
    def validate_reconciliation_amount(cls, value: Decimal | None) -> Decimal | None:
        if value is not None and value < 0:
            raise ValueError("nominal amount cannot be negative")
        return value

    @field_validator("confidence")
    @classmethod
    def validate_reconciliation_confidence(cls, value: Decimal) -> Decimal:
        if not Decimal("0") <= value <= Decimal("1"):
            raise ValueError("confidence must be between 0 and 1")
        return value


class ReconciliationBatchResult(BaseModel):
    """A batch of reconciliation comparison results."""

    total_summary_records: int
    matched_records: int
    unmatched_records: int
    results: list[ReconciliationResult]

    @field_validator("total_summary_records", "matched_records", "unmatched_records")
    @classmethod
    def validate_counts(cls, value: int) -> int:
        if value < 0:
            raise ValueError("record counts cannot be negative")
        return value


class VerifiedHolding(BaseModel):
    """A holding promoted from reconciliation into the verified ledger."""

    model_config = ConfigDict(str_strip_whitespace=True)

    verified_holding_id: str
    claimant_name: str
    isin: str
    verified_nominal_amount: Decimal
    evidence_id: str
    reconciliation_id: str
    verification_status: MatchStatus
    confidence: Decimal

    @field_validator("isin")
    @classmethod
    def validate_verified_isin(cls, value: str) -> str:
        normalized = value.strip().upper()
        if not ISIN_RE.fullmatch(normalized):
            raise ValueError(f"invalid ISIN: {value}")
        return normalized

    @field_validator("verified_nominal_amount")
    @classmethod
    def validate_verified_nominal_amount(cls, value: Decimal) -> Decimal:
        if value < 0:
            raise ValueError("verified nominal amount cannot be negative")
        return value

    @field_validator("confidence")
    @classmethod
    def validate_verified_confidence(cls, value: Decimal) -> Decimal:
        if not Decimal("0") <= value <= Decimal("1"):
            raise ValueError("confidence must be between 0 and 1")
        return value

    @field_validator("verification_status")
    @classmethod
    def validate_verification_status(cls, value: MatchStatus) -> MatchStatus:
        if value not in {MatchStatus.EXACT_MATCH, MatchStatus.CLOSE_MATCH}:
            raise ValueError("verified holdings can only use exact_match or close_match status")
        return value


class AllocationResult(BaseModel):
    """A pro-rata billing allocation row for one claimant."""

    model_config = ConfigDict(str_strip_whitespace=True)

    claimant: str
    verified_holdings: Decimal
    ownership_percentage: Decimal
    allocated_fee: Decimal

    @field_validator("verified_holdings", "ownership_percentage", "allocated_fee")
    @classmethod
    def validate_non_negative_decimal(cls, value: Decimal) -> Decimal:
        if value < 0:
            raise ValueError("allocation values cannot be negative")
        return value


class SummaryHolding(BaseModel):
    """A normalized holding row extracted from the Excel summary workbook."""

    model_config = ConfigDict(str_strip_whitespace=True)

    client_name: str
    fee_entity: str
    client_number: str | None = None
    include_in_fee_splitting: bool
    filing_date: date | None = None
    claimant_name: str | None = None
    subfund_name: str | None = None
    security_label: str
    primary_isin: str
    security_isins: list[str] = Field(default_factory=list)
    currency: str
    nominal_amount: Decimal
    source_workbook: Path
    source_sheet: str
    source_row: int
    source_column: int
    source_type: SourceType = SourceType.EXCEL

    @field_validator("currency")
    @classmethod
    def normalize_currency(cls, value: str) -> str:
        normalized = value.strip().upper()
        if len(normalized) != 3:
            raise ValueError("currency must be a three-letter code")
        return normalized

    @field_validator("primary_isin")
    @classmethod
    def validate_primary_isin(cls, value: str) -> str:
        normalized = value.strip().upper()
        if not ISIN_RE.fullmatch(normalized):
            raise ValueError(f"invalid ISIN: {value}")
        return normalized

    @field_validator("security_isins")
    @classmethod
    def validate_security_isins(cls, value: list[str]) -> list[str]:
        normalized = [item.strip().upper() for item in value]
        invalid = [item for item in normalized if not ISIN_RE.fullmatch(item)]
        if invalid:
            raise ValueError(f"invalid ISINs: {invalid}")
        return normalized

    @field_validator("nominal_amount")
    @classmethod
    def validate_nominal_amount(cls, value: Decimal) -> Decimal:
        if value < 0:
            raise ValueError("nominal amount cannot be negative")
        return value


class NormalizedSummaryHolding(SummaryHolding):
    """A summary holding whose match keys and identifiers have been normalized."""

    original_client_name: str
    original_fee_entity: str
    original_claimant_name: str | None = None
    original_subfund_name: str | None = None
    original_primary_isin: str
    original_security_isins: list[str] = Field(default_factory=list)
    original_currency: str


class ExcelIngestResult(BaseModel):
    """Structured output from parsing a holdings summary workbook."""

    source_workbook: Path
    source_sheet: str
    header_row: int
    metadata_rows: dict[str, int]
    holding_count: int
    holdings: list[SummaryHolding]


def parse_bool(value: object) -> bool:
    """Parse spreadsheet-style yes/no values into booleans."""

    if isinstance(value, bool):
        return value
    normalized = str(value).strip().lower()
    if normalized in {"yes", "y", "true", "1"}:
        return True
    if normalized in {"no", "n", "false", "0", ""}:
        return False
    raise ValueError(f"cannot parse boolean value: {value!r}")


def parse_optional_date(value: object) -> date | None:
    """Parse optional spreadsheet date values."""

    if value is None:
        return None
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, str) and not value.strip():
        return None
    parsed = datetime.fromisoformat(str(value))
    return parsed.date()
