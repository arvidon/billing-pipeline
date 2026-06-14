"""Run the deterministic claim-billing pipeline end to end."""

from __future__ import annotations

import argparse
import sys
from decimal import Decimal
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.billing.allocation import allocate_pro_rata
from app.billing.export import ALLOCATION_EXPORT_COLUMNS, write_allocation_csv
from app.ingest.evidence import (
    extract_evidence_records,
    write_entity_attribution_report_csv,
    write_evidence_records_csv,
)
from app.ingest.excel import ingest_summary_workbook, write_holdings_csv
from app.ingest.pdf import ingest_pdf_evidence
from app.models.domain import VerifiedHolding
from app.reconcile.matcher import reconcile_holdings, write_reconciliation_results_csv
from app.reconcile.normalization import (
    normalize_evidence_records,
    normalize_summary_holdings,
    write_normalized_entities_csv,
)
from app.reconcile.verified_holdings import (
    VERIFIED_HOLDING_COLUMNS,
    create_verified_holdings,
    write_verified_holdings_csv,
)


def run_pipeline(
    *,
    summary_workbook: Path,
    evidence_dir: Path,
    total_fee: Decimal,
    output_dir: Path,
) -> dict[str, Path]:
    """Run the existing pipeline modules and write standard CSV outputs."""

    output_dir.mkdir(parents=True, exist_ok=True)

    summary_result = ingest_summary_workbook(summary_workbook)
    normalized_summaries = normalize_summary_holdings(summary_result.holdings)
    normalized_summary_path = write_holdings_csv(
        normalized_summaries,
        output_dir / "normalized_summary_holdings.csv",
    )

    pdf_result = ingest_pdf_evidence(evidence_dir)
    evidence_result = extract_evidence_records(pdf_result.pages)
    normalized_evidence = normalize_evidence_records(evidence_result.records)
    evidence_records_path = write_evidence_records_csv(
        evidence_result,
        output_dir / "evidence_records.csv",
    )
    entity_attribution_report_path = write_entity_attribution_report_csv(
        evidence_result.records,
        output_dir / "entity_attribution_report.csv",
    )

    normalized_entities_path = write_normalized_entities_csv(
        summary_result.holdings,
        evidence_result.records,
        output_dir / "normalized_entities.csv",
    )

    reconciliation_batch = reconcile_holdings(normalized_summaries, normalized_evidence)
    reconciliation_results_path = write_reconciliation_results_csv(
        reconciliation_batch,
        output_dir / "reconciliation_results.csv",
    )

    verified_holdings = create_verified_holdings(reconciliation_batch.results)
    verified_holdings_path = write_verified_holdings_output(
        verified_holdings,
        output_dir / "verified_holdings.csv",
    )

    allocation_results_path = output_dir / "allocation_results.csv"
    if verified_holdings:
        allocation_results = allocate_pro_rata(verified_holdings, total_fee)
        write_allocation_csv(allocation_results, allocation_results_path)
    else:
        pd.DataFrame(columns=ALLOCATION_EXPORT_COLUMNS).to_csv(allocation_results_path, index=False)

    return {
        "normalized_summary_holdings": normalized_summary_path,
        "evidence_records": evidence_records_path,
        "entity_attribution_report": entity_attribution_report_path,
        "normalized_entities": normalized_entities_path,
        "reconciliation_results": reconciliation_results_path,
        "verified_holdings": verified_holdings_path,
        "allocation_results": allocation_results_path,
    }


def write_verified_holdings_output(holdings: list[VerifiedHolding], output_path: Path) -> Path:
    if holdings:
        return write_verified_holdings_csv(holdings, output_path)
    pd.DataFrame(columns=VERIFIED_HOLDING_COLUMNS).to_csv(output_path, index=False)
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the claim billing pipeline.")
    parser.add_argument("--summary-workbook", type=Path, default=Path("data/raw/pseudonymised holdings only.xlsx"))
    parser.add_argument("--evidence-dir", type=Path, default=Path("data/extracted"))
    parser.add_argument("--total-fee", type=Decimal, required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("outputs"))
    args = parser.parse_args()

    outputs = run_pipeline(
        summary_workbook=args.summary_workbook,
        evidence_dir=args.evidence_dir,
        total_fee=args.total_fee,
        output_dir=args.output_dir,
    )
    for name, path in outputs.items():
        print(f"{name}: {path}")


if __name__ == "__main__":
    main()
