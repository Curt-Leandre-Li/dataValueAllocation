from __future__ import annotations

import csv
import json
from dataclasses import asdict
from decimal import Decimal
from pathlib import Path
from typing import Any, Iterable, Mapping

from reporting.artifacts import write_allocation_artifacts
from reporting.schemas import (
    AuditLogEntry,
    ReportAssumption,
    ReportingArtifactManifest,
    ShuyuanReportingBundle,
)


SHUYUAN_ARTIFACT_NAMES = (
    "quality_assessment_report.md",
    "shuyuan_metering_statement.md",
    "allocation_simulation_comparison.csv",
    "allocation_confirmation_statement.md",
    "compliance_audit_summary.md",
    "assumptions.json",
    "audit_log.jsonl",
)

SIMULATION_FIELDNAMES = (
    "scheme_id",
    "scheme_name",
    "allocator_type",
    "status",
    "participant_source",
    "allocated_amount",
    "normalized_share",
    "not_applicable_reason",
)


def write_shuyuan_reporting_artifacts(
    bundle: ShuyuanReportingBundle,
    output_dir: Path,
) -> ReportingArtifactManifest:
    output_dir.mkdir(parents=True, exist_ok=True)

    legacy_paths = write_allocation_artifacts(
        bundle.allocation_result,
        output_dir,
        run_id=bundle.run.run_id,
        scenario=bundle.run.scenario or None,
        metadata={
            "is_demo_data": bundle.run.is_demo_data,
            "data_disclosure": bundle.run.data_disclosure,
        },
    )
    artifact_paths = {
        "metrics.json": legacy_paths.metrics_json,
        "run_summary.json": legacy_paths.run_summary_json,
        "source_level_allocation.csv": legacy_paths.source_level_allocation_csv,
        "demo_summary_report.md": legacy_paths.demo_summary_report_md,
    }
    artifact_paths.update(
        {
            artifact_name: output_dir / artifact_name
            for artifact_name in SHUYUAN_ARTIFACT_NAMES
        }
    )

    artifact_paths["quality_assessment_report.md"].write_text(
        render_quality_assessment_report(bundle),
        encoding="utf-8",
    )
    artifact_paths["shuyuan_metering_statement.md"].write_text(
        render_shuyuan_metering_statement(bundle),
        encoding="utf-8",
    )
    _write_allocation_simulation_comparison(
        artifact_paths["allocation_simulation_comparison.csv"],
        bundle,
    )
    artifact_paths["allocation_confirmation_statement.md"].write_text(
        render_allocation_confirmation_statement(bundle),
        encoding="utf-8",
    )
    artifact_paths["compliance_audit_summary.md"].write_text(
        render_compliance_audit_summary(bundle),
        encoding="utf-8",
    )
    _write_json(
        artifact_paths["assumptions.json"],
        build_assumptions_payload(bundle),
    )
    _write_audit_log(
        artifact_paths["audit_log.jsonl"],
        artifact_paths,
        run_id=bundle.run.run_id,
    )
    return ReportingArtifactManifest(artifact_paths=artifact_paths)


def render_quality_assessment_report(bundle: ShuyuanReportingBundle) -> str:
    lines = [
        "# Quality Assessment Report",
        "",
        f"Run ID: {bundle.run.run_id}",
        f"Scenario: {_format_optional(bundle.run.scenario)}",
        f"Demo/simulated disclosure: {bundle.run.data_disclosure}",
        "",
    ]
    quality_result = bundle.quality_result
    if quality_result is None:
        lines.extend(
            (
                "Quality assessment result: not provided.",
                "",
                "No quality score or quality adjustment factor is fabricated.",
            )
        )
        return "\n".join(lines) + "\n"

    lines.extend(
        (
            f"Total quality score: {_format_value(quality_result.total_quality_score)}",
            "Quality adjustment factor: "
            f"{_format_value(quality_result.quality_adjustment_factor)}",
            f"Adjustment policy: {quality_result.adjustment_policy_code}",
            f"Adjustment source type: {quality_result.adjustment_source_type}",
            "",
            "## Dimension Summary",
            "",
        )
    )
    for dimension_name, dimension_score in quality_result.dimension_scores.items():
        lines.append(
            f"- {dimension_name}: {_format_value(dimension_score.score)} "
            f"(weight {_format_value(dimension_score.weight)})"
        )

    lines.extend(("", "## Assumptions", ""))
    lines.extend(f"- {assumption}" for assumption in quality_result.assumptions)
    return "\n".join(lines) + "\n"


def render_shuyuan_metering_statement(bundle: ShuyuanReportingBundle) -> str:
    lines = [
        "# Shuyuan Metering Statement",
        "",
        f"Run ID: {bundle.run.run_id}",
        f"Demo/simulated disclosure: {bundle.run.data_disclosure}",
        "",
    ]
    if not bundle.shuyuan_measurement_results:
        lines.extend(
            (
                "Shuyuan measurement results: not provided.",
                "No Shuyuan formula result is fabricated.",
            )
        )
        return "\n".join(lines) + "\n"

    for measurement in bundle.shuyuan_measurement_results:
        lines.extend(
            (
                f"## {measurement.standard_field_code} - {measurement.display_name}",
                "",
                f"- participant_id: {measurement.participant_id}",
                f"- base_shuyuan: {_format_value(measurement.base_shuyuan)}",
                "- scenario_coefficient: "
                f"{_format_value(measurement.scenario_coefficient)}",
                "- quality_adjustment_factor: "
                f"{_format_value(measurement.quality_adjustment_factor)}",
                "- measured_shuyuan_cost: "
                f"{_format_value(measurement.measured_shuyuan_cost)}",
                f"- base_evidence_level: {measurement.base_evidence_level}",
                f"- scenario_source_type: {measurement.scenario_source_type}",
                f"- quality_source_type: {measurement.quality_source_type}",
                "",
                "Assumptions:",
            )
        )
        lines.extend(f"- {assumption}" for assumption in measurement.assumptions)
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def render_allocation_confirmation_statement(bundle: ShuyuanReportingBundle) -> str:
    selected_scheme = _selected_scheme(bundle)
    lines = [
        "# Allocation Confirmation Statement",
        "",
        f"Run ID: {bundle.run.run_id}",
        f"Demo/simulated disclosure: {bundle.run.data_disclosure}",
        "",
        "This statement summarizes supplied allocation results. "
        "No calculations are run here.",
        "",
    ]
    if selected_scheme is None:
        lines.extend(
            (
                "Selected scheme: not available",
                "Total allocated: not available",
                "Status: not available",
            )
        )
        return "\n".join(lines) + "\n"

    lines.extend(
        (
            f"Selected scheme: {selected_scheme.scheme_id}",
            f"Scheme name: {selected_scheme.scheme_name}",
            f"Allocator type: {selected_scheme.allocator_type}",
            f"Status: {selected_scheme.status}",
            f"Total allocated: {_format_value(selected_scheme.total_allocated)}",
        )
    )
    if selected_scheme.not_applicable_reason:
        lines.append(f"Not applicable reason: {selected_scheme.not_applicable_reason}")
    return "\n".join(lines) + "\n"


def render_compliance_audit_summary(bundle: ShuyuanReportingBundle) -> str:
    return (
        "# Compliance Audit Summary\n"
        "\n"
        f"Run ID: {bundle.run.run_id}\n"
        f"Demo/simulated disclosure: {bundle.run.data_disclosure}\n"
        "\n"
        "This summary is not a legal certification. It records local MVP "
        "reporting assumptions, simulated-data status, source types, and "
        "artifact generation boundaries for review.\n"
        "\n"
        "- No real patient data is asserted.\n"
        "- No hospital integration is asserted.\n"
        "- No production compliance approval is asserted.\n"
    )


def build_assumptions_payload(bundle: ShuyuanReportingBundle) -> dict[str, object]:
    assumptions = list(_collect_assumptions(bundle))
    source_types = sorted({assumption.source_type for assumption in assumptions})
    return {
        "run_id": bundle.run.run_id,
        "scenario": bundle.run.scenario,
        "is_demo_data": bundle.run.is_demo_data,
        "data_disclosure": bundle.run.data_disclosure,
        "source_types": source_types,
        "assumptions": [asdict(assumption) for assumption in assumptions],
    }


def _collect_assumptions(
    bundle: ShuyuanReportingBundle,
) -> tuple[ReportAssumption, ...]:
    assumptions: list[ReportAssumption] = [
        ReportAssumption(
            category="data_disclosure",
            text=bundle.run.data_disclosure,
            source_type="reporting_input",
        ),
        *bundle.assumptions,
    ]
    if bundle.quality_result is not None:
        assumptions.extend(
            ReportAssumption(
                category="quality_assessment",
                text=assumption,
                source_type=bundle.quality_result.adjustment_source_type,
            )
            for assumption in bundle.quality_result.assumptions
        )
    for measurement in bundle.shuyuan_measurement_results:
        assumptions.extend(
            ReportAssumption(
                category="shuyuan_metering",
                text=assumption,
                source_type=measurement.quality_source_type,
            )
            for assumption in measurement.assumptions
        )
        assumptions.append(
            ReportAssumption(
                category="shuyuan_metering_source",
                text=(
                    f"{measurement.standard_field_code}: scenario "
                    f"{measurement.scenario_source_type}, quality "
                    f"{measurement.quality_source_type}, evidence "
                    f"{measurement.base_evidence_level}"
                ),
                source_type=measurement.scenario_source_type,
            )
        )
    if bundle.allocation_simulation_result is not None:
        assumptions.extend(
            ReportAssumption(
                category="allocation_simulation",
                text=assumption,
                source_type="public_result",
            )
            for assumption in bundle.allocation_simulation_result.assumptions
        )
        for scheme in bundle.allocation_simulation_result.scheme_results:
            assumptions.extend(
                ReportAssumption(
                    category=f"allocation_scheme:{scheme.scheme_id}",
                    text=assumption,
                    source_type="public_result",
                )
                for assumption in scheme.assumptions
            )
            if scheme.not_applicable_reason:
                assumptions.append(
                    ReportAssumption(
                        category=f"allocation_scheme:{scheme.scheme_id}",
                        text=scheme.not_applicable_reason,
                        source_type="public_result",
                    )
                )
    return tuple(assumptions)


def _write_allocation_simulation_comparison(
    path: Path,
    bundle: ShuyuanReportingBundle,
) -> None:
    with path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(
            csv_file,
            fieldnames=SIMULATION_FIELDNAMES,
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(_simulation_rows(bundle.allocation_simulation_result))


def _simulation_rows(simulation_result: object | None) -> tuple[dict[str, str], ...]:
    if simulation_result is None:
        return (
            {
                "scheme_id": "",
                "scheme_name": "",
                "allocator_type": "",
                "status": "not_applicable",
                "participant_source": "",
                "allocated_amount": "",
                "normalized_share": "",
                "not_applicable_reason": "allocation simulation result not provided",
            },
        )

    rows: list[dict[str, str]] = []
    for scheme in simulation_result.scheme_results:
        if not scheme.allocations:
            rows.append(_scheme_row(scheme))
            continue
        for allocation in scheme.allocations:
            rows.append(_scheme_row(scheme, allocation))
    return tuple(rows)


def _scheme_row(scheme: object, allocation: object | None = None) -> dict[str, str]:
    return {
        "scheme_id": scheme.scheme_id,
        "scheme_name": scheme.scheme_name,
        "allocator_type": scheme.allocator_type,
        "status": scheme.status,
        "participant_source": (
            "" if allocation is None else allocation.participant_id
        ),
        "allocated_amount": (
            "" if allocation is None else _format_value(allocation.allocated_amount)
        ),
        "normalized_share": (
            "" if allocation is None else _format_value(allocation.normalized_share)
        ),
        "not_applicable_reason": scheme.not_applicable_reason,
    }


def _selected_scheme(bundle: ShuyuanReportingBundle) -> object | None:
    simulation_result = bundle.allocation_simulation_result
    if simulation_result is None:
        return None
    if bundle.selected_scheme_id:
        for scheme in simulation_result.scheme_results:
            if scheme.scheme_id == bundle.selected_scheme_id:
                return scheme
    for scheme in simulation_result.scheme_results:
        if scheme.status == "applicable":
            return scheme
    return next(iter(simulation_result.scheme_results), None)


def _write_audit_log(
    path: Path,
    artifact_paths: Mapping[str, Path],
    *,
    run_id: str,
) -> None:
    entries = tuple(
        AuditLogEntry(
            event_type="artifact_written",
            artifact_name=artifact_name,
            path=artifact_path.name,
            run_id=run_id,
            message=f"Wrote local MVP artifact {artifact_name}.",
        )
        for artifact_name, artifact_path in sorted(artifact_paths.items())
    )
    path.write_text(
        "".join(json.dumps(asdict(entry), sort_keys=True) + "\n" for entry in entries),
        encoding="utf-8",
    )


def _write_json(path: Path, payload: Mapping[str, object]) -> None:
    path.write_text(
        json.dumps(_json_value(payload), indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _json_value(value: Any) -> object:
    if isinstance(value, Decimal):
        return _format_value(value)
    if isinstance(value, Mapping):
        return {str(key): _json_value(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [_json_value(item) for item in value]
    return value


def _format_optional(value: str) -> str:
    return value if value else "not specified"


def _format_value(value: object) -> str:
    if value is None:
        return "not available"
    if isinstance(value, Decimal):
        return format(value, "f")
    return str(value)
