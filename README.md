# claim-billing

An evidence-to-ledger pipeline for **group claim billing**. It reads a holdings summary workbook and a folder of broker/custodian evidence (PDFs), reconciles the two, promotes only verified holdings into a ledger, and splits a fee pool pro rata across claimants.

The core rule: **billing is never calculated from raw documents.** Documents become evidence records. Evidence is reconciled against the summary. Only reconciled holdings reach the verified ledger, and only the ledger feeds the allocator. Every step writes a CSV so a reviewer can trace each billed amount back to a page in a source document.

> For the full design rationale and target domain model, see [`ARCHITECTURE.md`](ARCHITECTURE.md). For known defects and open issues, see [`architecture_review.md`](architecture_review.md).

---

## Contents

- [Quick start](#quick-start)
- [Pipeline overview](#pipeline-overview)
- [Repository layout](#repository-layout)
- [Inputs](#inputs)
- [Stage by stage](#stage-by-stage)
- [Outputs](#outputs)
- [Running individual stages](#running-individual-stages)
- [Configuration](#configuration)
- [Testing](#testing)
- [Current status and known limitations](#current-status-and-known-limitations)
- [Roadmap](#roadmap)

---

## Quick start

Requires **Python 3.11+**.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# Run the whole pipeline with a fee pool of 100,000
python scripts/run_pipeline.py --total-fee 100000
```

The script prints the path of each CSV it writes (to `outputs/` by default).

### `run_pipeline.py` options

| Flag | Default | Description |
|---|---|---|
| `--total-fee` | *(required)* | Total fee pool to allocate, as a decimal. |
| `--summary-workbook` | `data/raw/pseudonymised holdings only.xlsx` | Holdings summary workbook. |
| `--evidence-dir` | `data/extracted` | Root folder of evidence, one subfolder per investor. |
| `--output-dir` | `outputs` | Where CSV outputs are written. Created if missing. |

---

## Pipeline overview

```text
 Summary workbook (.xlsx)                 Evidence folder (PDFs per investor)
          │                                            │
          ▼                                            ▼
  ingest/excel.py                               ingest/pdf.py
  wide table → long SummaryHolding              page text + OCR flag per page
          │                                            │
          │                                            ▼
          │                                    ingest/evidence.py
          │                                    ISINs, amounts, dates, claimant
          │                                    (validated by ingest/validators.py)
          │                                            │
          ▼                                            ▼
  reconcile/normalization.py  ◄────────────────────────┘
  canonical names, ISINs, currencies
          │
          ▼
  reconcile/matcher.py
  match on (claimant, ISIN), compare nominal amounts
          │
          ▼
  reconcile/verified_holdings.py
  promote exact_match / close_match only
          │
          ▼
  billing/allocation.py
  pro rata split of the fee pool by claimant
          │
          ▼
  outputs/*.csv
```

---

## Repository layout

```text
app/
  models/domain.py             Pydantic domain models and enums (single source of truth for shapes)
  ingest/
    excel.py                   Summary workbook parser (wide → long)
    pdf.py                     Page-level PDF text extraction with OCR-candidate detection
    evidence.py                Extracts EvidenceRecords from page text; dates, duplicates, diagnostics
    validators.py              Amount validation and context scoring (rejects refs, postcodes, addresses)
    registry.py                Inventory of evidence documents
    quality.py                 Markdown evidence-quality report
  reconcile/
    normalization.py           Canonical forms for names, ISINs, currencies
    matcher.py                 Deterministic summary ↔ evidence matching
    verified_holdings.py       Promotion of reconciled rows into the verified ledger
    reporting.py               Reconciliation dataframes and summary counts
  billing/
    allocation.py              Pro rata fee allocation
    export.py                  Allocation CSV export with fixed column order
  exports/                     Placeholder for future CSV/XLSX exporters
scripts/
  run_pipeline.py              End-to-end runner
config/
  entity_aliases.yaml          Entity alias map (currently empty)
data/
  raw/                         Original inputs: summary workbook + redacted evidence
  extracted/                   Working copy of evidence, one folder per investor
outputs/                       Generated CSVs and Markdown reports
tests/                         pytest suite, one file per module
ARCHITECTURE.md                Design document and target domain model
architecture_review.md         Review findings (P1–P3) and test gaps
```

---

## Inputs

### Summary workbook

`data/raw/pseudonymised holdings only.xlsx`: a single-sheet, **wide** table. The rows above the header hold bond metadata (ISINs and currencies per column). Each row below the header is a client/claimant/subfund, with one column per bond holding. The Excel ingester finds the header row, reads the ISIN and currency metadata rows above it, and turns every non-zero holding cell into one `SummaryHolding`. Each record keeps its sheet, row and column so it can be traced back.

### Evidence folder

`data/extracted/<Investor>/…`: broker and custodian statements, write-down notices and trade confirmations, grouped by investor folder (`Abigail`, `Bridget`, `Courtney`, `Denise`). Many filenames are German, e.g. *Bestätigung* = confirmation, *Auszug Positionen* = position statement, *Mitteilung Abschreiber* = write-down notice. The investor folder name is used as a fallback claimant when the document itself doesn't name one.

PDFs vary in quality: some pages have text and some are scans. Pages whose extracted text falls below a character threshold are flagged as **OCR candidates** rather than silently treated as empty. OCR is not implemented yet.

> ⚠️ Evidence contains pseudonymised but still sensitive client data. Don't commit unredacted documents or push `data/` to public remotes.

---

## Stage by stage

### 1. Excel ingest (`app/ingest/excel.py`)

- Detects the header row and the ISIN/currency metadata rows above it.
- Skips note and empty rows.
- Parses amounts to `Decimal`, never float.
- Drops zero holdings by default (`--include-zero-holdings` keeps them).

### 2. PDF ingest (`app/ingest/pdf.py`)

- Extracts text per page with `pypdf`.
- Records `document_id`, investor folder, page number, character count and a `needs_ocr` flag.
- Output: `PdfIngestResult` with one `PdfPageExtraction` per page.

### 3. Evidence extraction (`app/ingest/evidence.py`, `app/ingest/validators.py`)

For each page, the extractor:

1. Finds ISINs (`[A-Z]{2}[A-Z0-9]{9}\d`).
2. Finds candidate nominal amounts near each ISIN and runs them through the validators:
   - **Positive context** (`nominal`, `holding`, `position`, `face amount`, …) raises the score.
   - **Negative context** (`event id`, `reference`, `account number`, `postal code`, …) and address terms lower it or reject the amount.
   - Amounts below the minimum nominal (default **100,000**) are rejected.
   - Every rejected amount goes to `rejected_amount_candidates.csv` with the reasons.
3. Classifies dates by context: `statement_date`, `filing_date`, `trade_date`, `settlement_date`, `coupon_date`, `maturity_date`.
4. Attributes a claimant, either `extracted_from_document` or `inherited_from_investor_folder`.
5. Assigns a confidence score and a deterministic `evidence_id`.
6. Flags likely duplicates (same document family, ISIN and amount) in `duplicate_candidates.csv`.

### 4. Normalization (`app/reconcile/normalization.py`)

Puts names (case, punctuation, whitespace), ISINs and currency codes into canonical form so the matcher can compare exact keys. The matcher refuses un-normalized inputs and raises `TypeError`.

### 5. Reconciliation (`app/reconcile/matcher.py`)

Version 1 is **strict and deterministic**: it matches on *normalized claimant + primary ISIN* only. There is no fuzzy matching and no inferred names.

| Status | Condition | Confidence |
|---|---|---|
| `exact_match` | One candidate, amounts equal | 1.00 |
| `close_match` | One candidate, amount difference ≤ 1% of summary amount | 0.85 |
| `isin_only_match` | One candidate, amount difference > 1% | 0.60 |
| `multiple_candidates` | More than one candidate; the one with the closest amount is reported | 0.50 |
| `no_match` | No evidence with that claimant + ISIN | 0.00 |

### 6. Verified holdings (`app/reconcile/verified_holdings.py`)

Only `exact_match` and `close_match` rows that have an evidence ID and amount are promoted. The ledger uses the **evidence** amount, not the summary amount, and links back to both the `evidence_id` and the `reconciliation_id`.

### 7. Billing allocation (`app/billing/allocation.py`)

```text
claimant_share = claimant_verified_nominal / total_verified_nominal
allocated_fee  = claimant_share × total_fee
```

Holdings are summed per claimant across ISINs. A negative fee or a zero total holding raises `ValueError`. If the ledger is empty, the pipeline writes an allocation CSV with headers only instead of failing.

---

## Outputs

`run_pipeline.py` writes:

| File | Contents |
|---|---|
| `normalized_summary_holdings.csv` | Long-form summary holdings after normalization |
| `evidence_records.csv` | Every accepted evidence record with provenance and confidence |
| `entity_attribution_report.csv` | How each record's claimant was attributed |
| `normalized_entities.csv` | Raw → normalized names, ISINs and currencies from both sides |
| `reconciliation_results.csv` | One row per summary holding with match status, amounts and notes |
| `verified_holdings.csv` | The billing ledger |
| `allocation_results.csv` | Claimant, verified holdings, ownership %, allocated fee |

The stage CLIs below write the other files in `outputs/`: `pdf_evidence_inventory.csv`, `evidence_registry.csv`, `rejected_amount_candidates.csv`, `date_classifications.csv`, `duplicate_candidates.csv`, `evidence_quality_report.md`, `reconciliation_report.csv`. The diagnostic write-ups (`reconciliation_diagnostics.md`, `reconciliation_root_cause_analysis.md`) are analysis documents from earlier runs.

---

## Running individual stages

Each module has its own CLI, which helps when debugging one stage:

```bash
# Summary workbook → long holdings
python -m app.ingest.excel "data/raw/pseudonymised holdings only.xlsx" [--include-zero-holdings]

# PDF page inventory + OCR flags
python -m app.ingest.pdf data/extracted [--ocr-char-threshold N]

# Evidence document registry
python -m app.ingest.registry data/extracted

# Evidence extraction (+ rejected amounts, date classifications, duplicates)
python -m app.ingest.evidence data/extracted [--minimum-nominal 100000]

# Evidence quality report (Markdown)
python -m app.ingest.quality outputs/evidence_records.csv

# Reconciliation only
python -m app.reconcile.matcher "data/raw/pseudonymised holdings only.xlsx" data/extracted
```

Each one accepts `--output` to change where its main file is written. Run `--help` on any of them for the full list.

---

## Configuration

- **`config/entity_aliases.yaml`**: map from entity names to aliases. It is empty (`aliases: {}`) and not yet read by the matcher. It is the intended place to map investor-folder names and document spellings to summary claimant names (see the limitations below).
- **Minimum nominal amount**: `--minimum-nominal` on `app.ingest.evidence` (default 100,000).
- **OCR threshold**: `--ocr-char-threshold` on `app.ingest.pdf`.
- **Match tolerance**: the 1% close-match band is hard-coded in `app/reconcile/matcher.py` (`_within_one_percent`).

---

## Testing

```bash
pip install -e ".[dev]"
pytest
```

pytest is configured in `pyproject.toml` (`testpaths = ["tests"]`, `pythonpath = ["."]`). There is one test module per pipeline component: Excel ingest, PDF ingest, evidence extraction, validators, registry, normalization, matcher, reconciliation models and reporting, verified holdings, billing allocation and export.

---

## Current status and known limitations

The pipeline runs end to end, but on the current data **it produces no verified holdings**, so the allocation is empty. From `outputs/reconciliation_diagnostics.md`:

- 50 summary holdings, 131 evidence records, **50 × `no_match`**.
- 47 of those fail on **claimant mismatch**. Evidence is attributed to the investor folder (e.g. `COURTNEY`), while the summary names the legal claimant or subfund (e.g. a specific LLC or segregated portfolio).
- 3 fail because no evidence exists for that ISIN.

Other open issues from `architecture_review.md`:

- **P1**: Alternate ISINs on summary holdings are ignored; only the primary ISIN is matched.
- **P1**: `isin_only_match` is used for amount failures even when the claimant also matched.
- **P1**: Several exact evidence records for one holding block verification (`multiple_candidates`) instead of being deduplicated.
- **P2**: Duplicate detection is narrow. Allocation has no currency rounding or remainder policy. Provenance gets weaker after extraction. The two allocation CSV writers (`billing/allocation.py`, `billing/export.py`) use different columns.
- **P3**: Document IDs depend on file paths. Evidence model forward references are fragile.
- No OCR. Scanned pages are only flagged.
- Amounts are summed across currencies without FX conversion.
- No manual-resolution or exception records yet. Unmatched rows can't be accepted by a reviewer.

---

## Roadmap

Roughly in priority order, following `ARCHITECTURE.md`:

1. **Entity resolution**: load `entity_aliases.yaml` and map investor folders and document names to summary claimants, so matches can succeed.
2. **Matcher fixes**: match on alternate ISINs, deduplicate identical evidence, use clearer amount-mismatch statuses.
3. **Exceptions and manual resolutions**: explicit, auditable resolution records that can promote a holding into the ledger.
4. **Billing rules**: currency-aware rounding with a remainder policy, inclusion and exclusion by fee entity, grouping options, time-weighted holdings.
5. **OCR** for scanned pages, and **email** ingestion.
6. **Persistence and API**: SQLAlchemy models and a FastAPI app (`/health`, `/ingest/*`, `/reconcile`, `/billing/allocate`). Both dependencies are already declared.
7. **Audit outputs**: per-client invoice schedules, an audit trail report, XLSX/PDF exports.
