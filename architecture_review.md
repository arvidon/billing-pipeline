# Architecture Review

Review focus: incorrect assumptions, reconciliation edge cases, duplicate evidence, Decimal precision, missing provenance, status assignment, and test coverage.

## Findings

### P1: Real-data reconciliation currently cannot match extracted evidence

Evidence extraction does not populate claimant, subfund, or fee-entity names. It sets `client_name` to the investor folder and leaves the matching names empty in `app/ingest/evidence.py:134`.

The matcher then indexes evidence by `claimant_name or subfund_name or client_name` in `app/reconcile/matcher.py:121`. In practice, that means extracted PDF evidence is matched using folder names, while summary holdings are matched using claimant names from Excel. The current pipeline output reflects this: `outputs/reconciliation_results.csv` contains only `no_match` rows, which then produces empty verified holdings and empty allocation output.

Impact: the pipeline can successfully extract evidence records but cannot turn them into verified holdings from the current dataset.

Recommendation: introduce an explicit entity extraction or folder-to-claimant mapping stage before reconciliation. Do not rely on investor folder as a claimant fallback unless that mapping is validated and recorded.

### P1: Reconciliation ignores alternate ISINs from summary holdings

Excel ingestion keeps all detected ISINs in `security_isins`, but chooses only the first value as `primary_isin` in `app/ingest/excel.py:92`. Reconciliation then uses only `summary.primary_isin` in `app/reconcile/matcher.py:70`.

Impact: a valid evidence record can be missed when the summary row contains multiple ISINs for the same security family, such as Reg S and 144A variants.

Recommendation: match against all known summary ISINs, or introduce a security identity model that groups equivalent ISINs deliberately.

### P1: `ISIN_ONLY_MATCH` is assigned for amount failures even when claimant also matches

When claimant and ISIN match but the amount is missing or differs by more than 1%, the matcher returns `isin_only_match` in `app/reconcile/matcher.py:107`. Batch statistics then count every non-`no_match` status as matched in `app/reconcile/matcher.py:44`.

Impact: records with missing or materially different amounts can be counted as matched even though they are not verified. The status name is also misleading because the claimant did match.

Recommendation: add explicit statuses such as `amount_missing` or `amount_mismatch`, or keep these as unresolved exceptions. Batch matched counts should distinguish verified/reconcilable records from exception records.

### P1: Multiple exact evidence records block verification

The matcher returns `multiple_candidates` before checking whether all candidates agree on amount in `app/reconcile/matcher.py:85`. Verified holdings deliberately exclude `multiple_candidates` in `app/reconcile/verified_holdings.py:20`.

Impact: duplicated evidence for the same claimant, ISIN, and amount can prevent a true exact match from becoming a verified holding.

Recommendation: distinguish conflicting multiple candidates from duplicate confirming candidates. Duplicate confirming candidates should either verify with a duplicate flag or be routed to a lower-risk review state.

### P2: Duplicate detection is too narrow

Duplicate detection skips records without a structured amount or structured date in `app/ingest/evidence.py:383`, and only flags groups with more than one document ID in `app/ingest/evidence.py:390`.

Impact: repeated snippets within the same document, repeated pages, and records with dates retained only in `evidence_text` are not flagged. The current `outputs/duplicate_candidates.csv` is empty despite evidence extraction producing many candidate records.

Recommendation: add separate duplicate classes for same-document repetition and cross-document duplication. Consider fingerprints that use document family, ISIN, and amount even when date classification is unavailable.

### P2: Decimal allocation lacks currency rounding and remainder policy

Allocation uses `Decimal`, but division and multiplication rely on the active Decimal context in `app/billing/allocation.py:37`. The result is not quantized to currency precision, and no final-cent remainder policy is applied.

Impact: exported fees may contain arbitrary decimal scale. If consumers round values independently, allocated fees may not sum exactly to the total invoice amount.

Recommendation: add an explicit currency scale, rounding mode, and deterministic remainder allocation rule. Tests should assert that rounded allocations sum exactly to the billed fee.

### P2: Provenance weakens after evidence extraction

`EvidenceRecord` keeps document/page/snippet provenance, but `ReconciliationResult`, `VerifiedHolding`, and `AllocationResult` do not carry source document path, page text, summary row, or summary cell provenance. Later outputs therefore become harder to audit without joining back through separate files.

Impact: invoice and ledger outputs are not self-explanatory audit artifacts. A reviewer must manually trace `evidence_id` and `reconciliation_id` across multiple CSVs.

Recommendation: carry essential provenance into reconciliation and verified ledger outputs, or provide a canonical joined audit export from the registry.

### P2: Pipeline omits important QA artifacts

`scripts/run_pipeline.py` writes the core CSV outputs but does not write PDF inventory, evidence registry, rejected amount candidates, date classifications, duplicate candidates, or a quality summary. It also writes an empty allocation CSV when there are no verified holdings.

Impact: the pipeline can appear to have completed cleanly while producing no billable allocation. Diagnostic evidence needed to understand why is not emitted by the main runner.

Recommendation: make QA outputs first-class pipeline artifacts and emit an explicit pipeline status when verified holdings are empty.

### P2: Normalization layer is not the canonical implementation

`app/reconcile/normalization.py` is empty, and `tests/test_normalization.py` is empty. The pipeline imports the private `_normalize_name` helper from `app/reconcile/matcher.py`.

Impact: deterministic normalization is duplicated conceptually but not implemented as a public, testable layer. Alias support from the earlier design is not active.

Recommendation: implement the public normalization module and make matcher and pipeline depend on it. Keep private matcher helpers limited to matcher-local behavior.

### P3: Evidence model forward references are fragile

`EvidenceExtractionResult` references `RejectedAmountCandidate`, `DateClassification`, and `DuplicateCandidate` before those classes are defined in `app/models/domain.py`.

Impact: this currently works under the active runtime, but it is more fragile across Pydantic versions and import paths.

Recommendation: define referenced models before aggregate result models, or explicitly rebuild models after declaration.

### P3: Document IDs are path-derived

PDF document IDs are generated from the relative path in `app/ingest/pdf.py`.

Impact: moving or renaming a source file changes its document ID even when the document contents are unchanged.

Recommendation: use a content checksum, or store both a stable content hash and a path-derived location identifier.

### P3: Document family calculation uses character stripping

`document_family` uses `rstrip("ens")` in `app/ingest/evidence.py`, which removes any trailing `e`, `n`, or `s` characters rather than a specific suffix.

Impact: document family keys can be distorted unexpectedly, which can affect duplicate grouping.

Recommendation: replace this with explicit suffix removal or a clearer filename normalization rule.

### P3: Allocation CSV writers disagree on column names

`app/billing/allocation.py` writes `claimant`, while `app/billing/export.py` writes `claimant_name`.

Impact: downstream consumers can receive different schemas depending on which writer is used.

Recommendation: keep one canonical allocation export function and schema.

## Test Coverage Gaps

- `tests/test_normalization.py` is empty, so case, punctuation, suffix, and alias behavior are not tested.
- There is no real-data integration test asserting the expected number of reconciled, verified, or allocated records.
- There is no test for matching against alternate summary ISINs in `security_isins`.
- There is no test for claimant/ISIN matches where evidence amount is missing.
- There is no test for multiple evidence candidates that agree exactly on amount.
- There is no test for duplicate detection within the same document.
- There is no test for duplicate detection when a date exists only in unstructured evidence text.
- There is no allocation test for rounding, currency scale, or final-fee sum invariants.
- There is no test ensuring provenance survives from summary and evidence into ledger/audit outputs.
- Current tests can be run by direct function import, but the project should also have a reliable `pytest` entry point so discovery, fixtures, and parametrization are exercised consistently.

## Overall Assessment

The codebase has a sensible staged shape: ingest, extract, normalize, reconcile, verify, allocate, export. The main architectural risk is that the pipeline is already able to produce polished-looking CSVs while the current real-data reconciliation path produces no verified holdings.

Before adding billing sophistication, the next highest-value work is to make entity normalization and claimant mapping explicit, fix status semantics around amount exceptions, and strengthen duplicate/provenance reporting. Those changes will make later reconciliation decisions auditable instead of merely mechanical.
