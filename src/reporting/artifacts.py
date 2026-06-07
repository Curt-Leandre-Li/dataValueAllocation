from __future__ import annotations

import csv
import json
from collections.abc import Mapping
from pathlib import Path

if __package__ == "src.reporting":
    from ..allocation.allocation_result import AllocationResult
else:
    from allocation.allocation_result import AllocationResult

from .schemas import AllocationArtifactPaths, PRD_SIMULATION_REPORT_TITLE


ARTIFACT_SCHEMA_VERSION = "1.0"
PARTICIPANT_FIELDNAMES = (
    "participant_id",
    "participant_display_name",
    "raw_contribution",
    "normalized_share",
    "allocated_amount",
)


def build_metrics(allocation_result: AllocationResult) -> dict[str, object]:
    participant_results = allocation_result.participant_results
    return {
        "participant_count": len(participant_results),
        "total_raw_contribution": sum(
            _number_or_zero(result.raw_contribution) for result in participant_results
        ),
        "total_allocated_amount": allocation_result.total_allocated_amount,
        "normalized_share_total": sum(
            _number_or_zero(result.normalized_share) for result in participant_results
        ),
        "has_diagnostics": bool(allocation_result.diagnostics)
        or any(result.diagnostics for result in participant_results),
    }


def build_run_summary(
    allocation_result: AllocationResult,
    *,
    run_id: str,
    scenario: str | None = None,
    metadata: Mapping[str, object] | None = None,
) -> dict[str, object]:
    _require_text(run_id, "run_id")
    return {
        "artifact_schema_version": ARTIFACT_SCHEMA_VERSION,
        "run_id": run_id,
        "scenario": scenario,
        "metrics": build_metrics(allocation_result),
        "diagnostics": dict(allocation_result.diagnostics),
        "metadata": dict(metadata or {}),
    }


def build_source_level_rows(
    allocation_result: AllocationResult,
) -> tuple[dict[str, object], ...]:
    return tuple(
        {
            "participant_id": result.participant_id,
            "participant_display_name": result.participant_display_name,
            "raw_contribution": result.raw_contribution,
            "normalized_share": result.normalized_share,
            "allocated_amount": result.allocated_amount,
        }
        for result in allocation_result.participant_results
    )


def render_demo_summary_report(
    allocation_result: AllocationResult,
    *,
    title: str = PRD_SIMULATION_REPORT_TITLE,
) -> str:
    _require_text(title, "title")
    metrics = build_metrics(allocation_result)
    lines = [
        f"# {title}",
        "",
        f"- Participant count: {metrics['participant_count']}",
        f"- Total raw contribution: {_format_value(metrics['total_raw_contribution'])}",
        f"- Total allocated amount: {_format_value(metrics['total_allocated_amount'])}",
        f"- Normalized share total: {_format_value(metrics['normalized_share_total'])}",
        "",
        "## Participant Allocations",
        "",
    ]

    rows = build_source_level_rows(allocation_result)
    if not rows:
        lines.append("No participant allocation rows.")
        return "\n".join(lines) + "\n"

    lines.extend(
        (
            "| participant_id | participant_display_name | raw_contribution | normalized_share | allocated_amount |",
            "| --- | --- | ---: | ---: | ---: |",
        )
    )
    lines.extend(_render_participant_row(row) for row in rows)
    return "\n".join(lines) + "\n"


def write_allocation_artifacts(
    allocation_result: AllocationResult,
    output_dir: Path,
    *,
    run_id: str,
    scenario: str | None = None,
    metadata: Mapping[str, object] | None = None,
) -> AllocationArtifactPaths:
    _require_text(run_id, "run_id")
    output_dir.mkdir(parents=True, exist_ok=True)

    paths = AllocationArtifactPaths(
        metrics_json=output_dir / "metrics.json",
        run_summary_json=output_dir / "run_summary.json",
        source_level_allocation_csv=output_dir / "source_level_allocation.csv",
        demo_summary_report_md=output_dir / "demo_summary_report.md",
    )

    _write_json(paths.metrics_json, build_metrics(allocation_result))
    _write_json(
        paths.run_summary_json,
        build_run_summary(
            allocation_result,
            run_id=run_id,
            scenario=scenario,
            metadata=metadata,
        ),
    )
    _write_source_level_csv(
        paths.source_level_allocation_csv,
        build_source_level_rows(allocation_result),
    )
    paths.demo_summary_report_md.write_text(
        render_demo_summary_report(allocation_result),
        encoding="utf-8",
    )
    return paths


def _number_or_zero(value: float | None) -> float:
    if value is None:
        return 0.0
    return value


def _format_value(value: object) -> str:
    if value is None:
        return "not available"
    return str(value)


def _render_participant_row(row: Mapping[str, object]) -> str:
    return "| " + " | ".join(_format_value(row[field]) for field in PARTICIPANT_FIELDNAMES) + " |"


def _write_json(path: Path, payload: Mapping[str, object]) -> None:
    path.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _write_source_level_csv(
    path: Path,
    rows: tuple[dict[str, object], ...],
) -> None:
    with path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(
            csv_file,
            fieldnames=PARTICIPANT_FIELDNAMES,
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(rows)


def _require_text(value: str, field_name: str) -> None:
    if not value.strip():
        raise ValueError(f"{field_name} is required.")
