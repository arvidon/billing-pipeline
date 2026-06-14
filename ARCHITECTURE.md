# Claim Billing Architecture

## Purpose

This project builds a reliable evidence-to-billing pipeline for group claim billing and accounts management in a corporate law setting.

The system reads heterogeneous evidence, such as Excel summaries, broker or custodian PDFs, and later emails, and converts it into a verified holdings ledger. The ledger is then used to calculate a pro rata billing split and produce audit-friendly outputs for review, invoicing, and exception handling.

The central design principle is that billing should never be calculated directly from raw documents. Raw documents are first converted into evidence records, reconciled against summary data, reviewed where necessary, and only then promoted into a verified ledger.

## Current Data Shape

The current workspace contains:

- `data/raw/pseudonymised holdings only.xlsx`: a pseudonymised holdings summary workbook.
- `data/extracted/`: extracted investor evidence folders containing PDFs and Excel files.
- `data/extracted/Abigail/`
- `data/extracted/Bridget/`
- `data/extracted/Courtney/`
- `data/extracted/Denise/`

The summary workbook has one sheet. The useful table starts around row 11. Rows above the header contain bond metadata, including ISINs and currencies. The table is wide: each investor or subfund row has multiple bondholding columns. The ingestion layer should normalize this into a long table with one row per holder, ISIN, date, and amount.

The PDFs are mixed. Some pages contain extractable text; others appear scanned or image-based and may require OCR. For example, one Deutsche Bank PDF has text on some pages and zero extracted text on others. PDF parsing must therefore be confidence-aware and page-aware.

## Workflow

### Step 1: Extract Evidence Into Clean Holdings Table

Input files are parsed into structured evidence records.

For Excel:

- Detect workbook sheets.
- Identify title, note, metadata, and table regions.
- Extract client fields from the main table.
- Extract ISIN and currency metadata from rows above the table.
- Convert the wide holdings table into normalized long-form records.

For PDFs:

- Extract text from each page.
- Detect pages with no text and mark them as OCR candidates.
- Extract candidate names, ISINs, currencies, nominal amounts, dates, and document types.
- Preserve source provenance for every extracted value.

For emails, later:

- Parse sender, recipient, subject, sent date, body, and attachments.
- Extract holdings or transaction events from the body and linked attachments.

### Step 2: Reconcile Evidence Against Excel Summary

The reconciliation layer compares extracted evidence against the summary workbook.

Matching dimensions:

- Client or investor name.
- Fee entity.
- Claimant or subfund name.
- ISIN.
- Currency.
- Nominal amount.
- Filing or as-of date.
- Source document type.

Expected match statuses:

- `exact_match`: evidence and summary agree.
- `amount_mismatch`: same entity and ISIN, different amount.
- `missing_in_evidence`: summary row has no supporting evidence.
- `missing_in_summary`: evidence record not represented in the summary.
- `ambiguous_entity`: holder or subfund could map to more than one party.
- `possible_transfer`: evidence suggests a sale or acquisition between claimants.
- `needs_ocr`: relevant PDF page has no extractable text.
- `needs_manual_review`: deterministic rules cannot resolve the issue.

### Step 3: Resolve Exceptions

Exceptions should be resolved through structured rules or manual decisions.

Rules can cover:

- Known aliases for investors and subfunds.
- Rounding tolerances.
- Date windows for filings or transfers.
- Joint holdings that should only be counted once.
- Fee entity grouping choices.
- Legal personality rules for subfunds.

Manual review should create explicit resolution records. The system should not silently mutate source data. A resolution record should explain what was decided, who or what made the decision, when it was made, and which source records it affects.

### Step 4: Create Final Verified Holdings Ledger

The verified ledger is the source of truth for billing.

A holding can enter the ledger only if it is:

- Reconciled automatically with sufficient confidence; or
- Accepted through an explicit manual resolution.

The ledger should retain:

- The normalized holding.
- Source evidence references.
- Reconciliation status.
- Manual override reference, if any.
- Billing eligibility.
- Effective dates, where holdings can change over time.

### Step 5: Calculate Billing Split

Billing is calculated from the verified ledger, not from raw documents.

The allocator should support:

- Pro rata allocation by nominal holding amount.
- Inclusion or exclusion by client, fee entity, or holding.
- Grouping by investor, fee entity, claimant, or subfund.
- Time-weighting when holdings change during the billing period.
- Matter-level fee pools.
- Rounding rules.
- Minimum charges or caps, if later required.

For the first version, the allocator should calculate each billing entity's share as:

```text
entity_share = eligible_entity_nominal / total_eligible_nominal
entity_fee = entity_share * total_fee_pool
```

Later versions can add time-weighted holdings:

```text
weighted_nominal = nominal_amount * active_days_in_period / total_days_in_period
```

### Step 6: Generate Invoices and Audit Report

Outputs should be useful both for billing and legal/accounting review.

Initial outputs:

- Clean normalized holdings CSV.
- Evidence extraction report.
- Reconciliation report.
- Exceptions report.
- Verified holdings ledger.
- Billing allocation CSV/XLSX.

Later outputs:

- Per-client invoice schedules.
- Audit report showing source documents and reconciliation trail.
- Reviewer dashboard.
- PDF invoice packs.

## Canonical Domain Model

The system should use a small set of explicit domain objects. These can be implemented as Pydantic models first, then mapped to SQLAlchemy models later if persistence is needed.

### SourceDocument

Represents an input file.

Fields:

- `document_id`
- `path`
- `filename`
- `document_type`
- `investor_folder`
- `page_count`
- `parser`
- `ingested_at`
- `checksum`

### EvidenceRecord

Represents a structured fact extracted from a source document.

Fields:

- `evidence_id`
- `document_id`
- `source_type`
- `source_page`
- `source_cell`
- `client_name`
- `fee_entity`
- `claimant_name`
- `subfund_name`
- `isin`
- `currency`
- `nominal_amount`
- `as_of_date`
- `filing_date`
- `transaction_date`
- `evidence_text`
- `confidence`
- `extraction_method`

### SummaryHolding

Represents a normalized row from the Excel summary.

Fields:

- `summary_id`
- `client_name`
- `fee_entity`
- `client_number`
- `include_in_fee_splitting`
- `filing_date`
- `claimant_name`
- `subfund_name`
- `isin`
- `currency`
- `nominal_amount`
- `source_sheet`
- `source_row`
- `source_column`

### ReconciliationResult

Represents the comparison between summary data and evidence.

Fields:

- `reconciliation_id`
- `summary_id`
- `evidence_id`
- `match_status`
- `match_score`
- `amount_difference`
- `date_difference_days`
- `notes`

### ExceptionRecord

Represents an unresolved or manually resolved issue.

Fields:

- `exception_id`
- `severity`
- `status`
- `reason`
- `related_summary_ids`
- `related_evidence_ids`
- `recommended_action`
- `resolution`
- `resolved_by`
- `resolved_at`

### VerifiedHolding

Represents the final billing-ready holding.

Fields:

- `holding_id`
- `client_name`
- `fee_entity`
- `billing_entity`
- `claimant_name`
- `subfund_name`
- `isin`
- `currency`
- `nominal_amount`
- `effective_from`
- `effective_to`
- `include_in_billing`
- `verification_status`
- `source_reconciliation_ids`
- `manual_resolution_id`

### BillingRule

Represents configuration for fee allocation.

Fields:

- `rule_id`
- `matter_id`
- `billing_period_start`
- `billing_period_end`
- `fee_pool_amount`
- `allocation_basis`
- `group_by`
- `include_only_verified`
- `rounding_precision`
- `minimum_fee`
- `notes`

### BillingAllocation

Represents one calculated billing output row.

Fields:

- `allocation_id`
- `billing_entity`
- `eligible_nominal`
- `total_eligible_nominal`
- `allocation_ratio`
- `allocated_fee`
- `rounding_adjustment`
- `rule_id`

## Proposed Repository Structure

```text
claim-billing/
  app/
    main.py

    models/
      domain.py
      db.py

    ingest/
      excel.py
      pdf.py
      email.py

    reconcile/
      matcher.py
      exceptions.py

    billing/
      allocator.py
      rules.py

    exports/
      csv.py
      xlsx.py

  tests/
    test_excel_ingest.py
    test_pdf_ingest.py
    test_reconcile_matcher.py
    test_billing_allocator.py

  data/
    raw/
    extracted/

  outputs/
```

## Module Responsibilities

### `app/main.py`

FastAPI entrypoint.

Early endpoints:

- `GET /health`
- `POST /ingest/excel`
- `POST /ingest/evidence`
- `POST /reconcile`
- `POST /billing/allocate`

In the first implementation, the CLI or tests may drive the pipeline before the API is fully useful.

### `models/domain.py`

Pydantic models for the canonical domain objects.

This module should enforce:

- Required fields.
- Date parsing.
- Numeric amount validation.
- Allowed status values.
- Currency and ISIN shape checks.

### `models/db.py`

SQLAlchemy models, later.

This should not be built until the in-memory/file-based pipeline is stable enough to know what should be persisted.

### `ingest/excel.py`

Parses the holdings summary workbook.

Responsibilities:

- Load workbook.
- Detect header row.
- Extract ISIN and currency metadata.
- Normalize wide rows into long `SummaryHolding` records.
- Preserve row and column provenance.

### `ingest/pdf.py`

Parses PDF evidence.

Responsibilities:

- Extract per-page text.
- Identify pages requiring OCR.
- Extract candidate holdings using deterministic patterns first.
- Return structured `EvidenceRecord` objects.
- Preserve source page and text snippets.

The first version should not attempt perfect PDF understanding. It should make extraction quality visible.

### `ingest/email.py`

Placeholder for later email parsing.

Responsibilities:

- Parse email metadata.
- Extract text body.
- Link attachments to source records.
- Feed attachments into the PDF or Excel parsers.

### `reconcile/matcher.py`

Compares `SummaryHolding` and `EvidenceRecord` rows.

Responsibilities:

- Normalize names.
- Normalize ISINs and currencies.
- Match exact holdings.
- Apply amount tolerances.
- Detect missing or ambiguous records.
- Produce `ReconciliationResult` objects.

### `reconcile/exceptions.py`

Creates and manages exception records.

Responsibilities:

- Convert unresolved reconciliation statuses into exceptions.
- Apply deterministic resolution rules.
- Record manual resolutions.

### `billing/rules.py`

Defines billing configuration.

Responsibilities:

- Validate billing periods.
- Validate fee pools.
- Define grouping logic.
- Define inclusion/exclusion rules.

### `billing/allocator.py`

Calculates pro rata fee allocations.

Responsibilities:

- Filter eligible verified holdings.
- Group holdings by billing entity.
- Calculate total eligible nominal.
- Calculate allocation ratios.
- Apply rounding.
- Return `BillingAllocation` rows.

### `exports/csv.py`

Writes tabular outputs to CSV.

### `exports/xlsx.py`

Writes reviewer-friendly Excel workbooks.

The XLSX output should include separate sheets for:

- Normalized summary holdings.
- Extracted evidence.
- Reconciliation results.
- Exceptions.
- Verified ledger.
- Billing allocation.

## Technology Choices

### Python

Python should be the primary language because the project is document-heavy, data-heavy, and test-heavy. The ecosystem is strong for Excel parsing, PDF extraction, reconciliation logic, and financial calculations.

### FastAPI

FastAPI is a good fit for exposing the pipeline as a service because it works naturally with Python type hints and Pydantic models. The API should come after the core pipeline has tests.

### Pydantic

Pydantic should define the domain layer. It gives strong validation around amounts, dates, statuses, and parsed records before data enters reconciliation or billing.

### pandas and openpyxl

Excel ingestion should use pandas for tabular normalization and openpyxl when cell-level workbook details are needed.

### pypdf, PyMuPDF, and pdfplumber

PDF parsing should be layered:

1. Use text extraction where possible.
2. Use table-aware extraction for structured PDF tables.
3. Mark zero-text pages for OCR.
4. Add OCR only for pages where it is necessary.

### SQLAlchemy

SQLAlchemy should be introduced after the first pipeline works. Starting with files and tests keeps the early system easier to reason about.

### pytest

Tests are essential because reconciliation and billing errors can silently produce wrong client invoices.

## LLM Usage

LLMs can help with document understanding, but should not be treated as the source of truth for billing.

Appropriate LLM usage:

- Classify document type.
- Extract structured JSON from messy text snippets.
- Suggest likely mappings for investor aliases.
- Explain unfamiliar legal or finance terms.
- Help draft audit narratives.

Required safeguards:

- Every extracted number must be traceable to a source document, page, or cell.
- LLM output must be validated by Pydantic models.
- Billing math must be deterministic.
- Reconciliation decisions must be reproducible or explicitly marked as manual.
- Confidence scores should affect review status.

## Implementation Milestones

### Milestone 1: Excel Summary Ingestion

Goal: parse `pseudonymised holdings only.xlsx` into normalized `SummaryHolding` rows.

Deliverables:

- `models/domain.py`
- `ingest/excel.py`
- `tests/test_excel_ingest.py`
- CSV output of normalized summary holdings.

### Milestone 2: Billing Allocator

Goal: calculate pro rata billing from clean verified holdings.

Deliverables:

- `billing/rules.py`
- `billing/allocator.py`
- `tests/test_billing_allocator.py`
- Example billing allocation output.

This milestone can proceed before PDF parsing is perfect, using the normalized Excel output as seed verified data.

### Milestone 3: PDF Evidence Inventory

Goal: inspect all PDFs and classify pages by extractability.

Deliverables:

- `ingest/pdf.py`
- `tests/test_pdf_ingest.py`
- Evidence inventory report listing page counts, text extraction counts, and OCR candidates.

### Milestone 4: Evidence Extraction

Goal: extract candidate holdings from PDFs with provenance and confidence.

Deliverables:

- Structured `EvidenceRecord` output.
- Pattern-based ISIN and amount extraction.
- Source snippets for audit.

### Milestone 5: Reconciliation

Goal: compare summary holdings against evidence.

Deliverables:

- `reconcile/matcher.py`
- `reconcile/exceptions.py`
- Reconciliation report.
- Exceptions report.

### Milestone 6: Verified Ledger and Exports

Goal: create final billing-ready outputs.

Deliverables:

- Verified holdings ledger.
- Billing allocation.
- Audit workbook.

### Milestone 7: API Layer

Goal: expose the pipeline through FastAPI.

Deliverables:

- `app/main.py`
- API endpoints for ingest, reconcile, allocate, and export.
- OpenAPI documentation.

## Testing Strategy

Tests should focus on correctness and traceability.

Excel tests:

- Header row detection.
- ISIN and currency extraction.
- Wide-to-long normalization.
- Empty and zero holding handling.
- Source cell provenance.

PDF tests:

- Per-page text extraction.
- OCR candidate detection.
- ISIN extraction.
- Amount extraction.
- Document-level provenance.

Reconciliation tests:

- Exact matches.
- Amount mismatches.
- Missing evidence.
- Missing summary records.
- Ambiguous names.
- Transfer-like cases.

Billing tests:

- Pro rata allocation.
- Excluded clients.
- Grouping by fee entity.
- Rounding behavior.
- Zero eligible holdings.
- Time-weighted holdings.

## Design Principles

- Keep raw evidence immutable.
- Preserve provenance for every extracted value.
- Normalize early, but do not discard source context.
- Separate extraction from reconciliation.
- Separate reconciliation from billing.
- Make uncertainty visible through statuses and confidence.
- Keep billing deterministic.
- Prefer narrow, well-tested modules over one large pipeline script.
- Introduce persistence only after the core domain model stabilizes.

## First Build Recommendation

Start with the narrowest useful path:

1. Build Pydantic domain models.
2. Implement Excel summary ingestion.
3. Normalize the workbook into long-form holdings.
4. Treat those rows as provisional verified holdings.
5. Implement the billing allocator.
6. Export the first billing split.

Then add PDF evidence extraction and reconciliation around that working core.

This creates a useful system quickly while leaving room for the harder document intelligence work to improve over time.
