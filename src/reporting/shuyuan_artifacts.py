from __future__ import annotations

import csv
import json
from dataclasses import asdict
from decimal import Decimal
from pathlib import Path
from typing import Any, Iterable, Mapping

from .artifacts import write_allocation_artifacts
from .schemas import (
    AuditLogEntry,
    PRD_ALLOCATION_CONFIRMATION_TITLE,
    PRD_COMPLIANCE_AUDIT_TITLE,
    PRD_QUALITY_REPORT_TITLE,
    PRD_SHUYUAN_METERING_TITLE,
    QUALITY_REPORT_REQUIRED_FIELDS,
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
    "contribution_source_type",
    "contribution_source_label",
    "source_assumption",
    "service_fee_recipient",
    "service_fee_amount",
    "service_fee_reason",
    "manual_adjustment_delta",
    "manual_adjustment_reason",
    "manual_adjustment_approver",
    "floor_amount",
    "cap_amount",
    "constraint_diagnostics",
    "not_applicable_reason",
)

QUALITY_FACTOR_60_70_ASSUMPTION_CODE = (
    "implementation_assumption_pending_product_approval"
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
        bundle,
    )
    return ReportingArtifactManifest(artifact_paths=artifact_paths)


def render_quality_assessment_report(bundle: ShuyuanReportingBundle) -> str:
    lines = [
        f"# {PRD_QUALITY_REPORT_TITLE}",
        "",
        f"Run ID: {bundle.run.run_id}",
        f"Scenario: {_format_optional(bundle.run.scenario)}",
        f"Demo/simulated disclosure: {bundle.run.data_disclosure}",
        "",
        "## Required PRD Quality Report Fields",
        "",
        *_quality_report_field_lines(bundle),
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
            "Score bounds: [0, 100]",
            "Weighted aggregation basis: supplied public QualityAssessmentResult.",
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
        for metric_score in dimension_score.metric_scores:
            lines.append(
                f"  - {metric_score.indicator_name}: "
                f"{_format_value(metric_score.score)} "
                f"(weight {_format_value(metric_score.weight)})"
            )

    lines.extend(("", "## Assumptions", ""))
    if quality_result.assumptions:
        lines.extend(f"- {assumption}" for assumption in quality_result.assumptions)
    else:
        lines.append("- no quality assumptions supplied")
    return "\n".join(lines) + "\n"


def render_shuyuan_metering_statement(bundle: ShuyuanReportingBundle) -> str:
    lines = [
        f"# {PRD_SHUYUAN_METERING_TITLE}",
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
        f"# {PRD_ALLOCATION_CONFIRMATION_TITLE}",
        "",
        f"Run ID: {bundle.run.run_id}",
        f"Demo/simulated disclosure: {bundle.run.data_disclosure}",
        "",
        "This statement summarizes supplied allocation results. "
        "No calculations are run here.",
        "Contribution source type is provenance only and is not used here as a "
        "hidden scoring multiplier.",
        "",
    ]
    daus_lines = render_daus_explanation_section(bundle)
    if daus_lines:
        lines.extend(daus_lines)
        lines.append("")
    if selected_scheme is None:
        lines.extend(
            (
                "Selected scheme: not available",
                "Total allocated: not available",
                "Status: not available",
                "",
                "Contract constraints: no contract constraints configured.",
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

    lines.extend(("", "## Contract Constraints", ""))
    constraint_lines = _scheme_constraint_lines(selected_scheme)
    if constraint_lines:
        lines.extend(constraint_lines)
    else:
        lines.append("No contract constraints configured.")

    lines.extend(("", "## Participant Provenance and Adjustments", ""))
    if selected_scheme.allocations:
        for allocation in selected_scheme.allocations:
            lines.extend(_allocation_detail_lines(allocation))
    else:
        lines.append("No participant allocation rows are supplied for this scheme.")

    diagnostic_lines = _non_selected_scheme_diagnostic_lines(bundle, selected_scheme)
    if diagnostic_lines:
        lines.extend(("", "## Other Scheme Diagnostics", ""))
        lines.extend(diagnostic_lines)
    return "\n".join(lines) + "\n"


def render_daus_explanation_section(bundle: ShuyuanReportingBundle) -> list[str]:
    daus_result = bundle.daus_result
    if daus_result is None:
        return [
            "## DAUS Contribution Utility Scoring",
            "",
            "DAUS result: not provided.",
            "No DAUS score, Shapley contribution, or contribution share is fabricated.",
        ]

    source_types = tuple(getattr(daus_result, "source_types", ()))
    source_basis = ", ".join(source_types) if source_types else "not supplied"
    measured_status = (
        "measured contribution evidence"
        if source_types and set(source_types) == {"measured_data"}
        else "simulation or non-measured contribution evidence"
    )
    lines = [
        "## DAUS Contribution Utility Scoring",
        "",
        "DAUS turns supplied public contribution evidence into participant "
        "utility scores for negotiation and simulation support. It is not final "
        "price adjudication or a signed contract split.",
        f"- status: {getattr(daus_result, 'status', '')}",
        f"- calculation_mode: {getattr(daus_result, 'calculation_mode', '')}",
        f"- used_shapley: {_format_value(getattr(daus_result, 'used_shapley', False))}",
        f"- algorithm_strategy: {getattr(daus_result, 'algorithm_strategy', 'legacy')}",
        f"- evidence_basis: {source_basis}",
        f"- measured_status: {measured_status}",
        f"- total_daus_score: {_format_value(getattr(daus_result, 'total_daus_score', ''))}",
        "",
        "| participant | role | adjusted_shuyuan | DAUS score | contribution share | source type | confidence |",
        "|---|---|---:|---:|---:|---|---:|",
    ]
    vectors = tuple(getattr(daus_result, "participant_vectors", ()))
    if not vectors:
        lines.append("| not_provided | not_provided |  |  |  |  |  |")
    for vector in vectors:
        lines.append(
            "| "
            f"{getattr(vector, 'participant_id', '')} | "
            f"{getattr(vector, 'role', '')} | "
            f"{_format_value(getattr(vector, 'adjusted_shuyuan', ''))} | "
            f"{_format_value(getattr(vector, 'daus_score', ''))} | "
            f"{_format_value(getattr(vector, 'contribution_share', ''))} | "
            f"{getattr(vector, 'contribution_source_type', '')} | "
            f"{_format_value(getattr(vector, 'confidence_level', ''))} |"
        )
    dynamic_result = getattr(daus_result, "dynamic_shapley_result", None)
    if dynamic_result is not None:
        matrix = getattr(dynamic_result, "matrix", None)
        task_ids = tuple(getattr(matrix, "task_ids", ())) if matrix is not None else ()
        lines.extend(
            (
                "",
                "MD-DShap matrix summary:",
                f"- status: {getattr(dynamic_result, 'status', '')}",
                f"- task_count: {_format_value(len(task_ids))}",
                "- updated_task_ids: "
                f"{', '.join(getattr(dynamic_result, 'updated_task_ids', ())) or 'none'}",
                "- unchanged_task_ids: "
                f"{', '.join(getattr(dynamic_result, 'unchanged_task_ids', ())) or 'none'}",
                f"- cache_hits: {_format_value(getattr(dynamic_result, 'cache_hits', 0))}",
                f"- cache_misses: {_format_value(getattr(dynamic_result, 'cache_misses', 0))}",
            )
        )
    assumptions = tuple(getattr(daus_result, "assumptions", ()))
    if assumptions:
        lines.extend(("", "DAUS assumptions:"))
        lines.extend(f"- {assumption}" for assumption in assumptions)
    audit_records = tuple(getattr(daus_result, "audit_records", ()))
    if audit_records:
        lines.extend(("", "DAUS audit notes:"))
        lines.extend(
            "- "
            f"{getattr(record, 'event_type', '')}: "
            f"{getattr(record, 'message', '')}"
            for record in audit_records
        )
    return lines


def render_compliance_audit_summary(bundle: ShuyuanReportingBundle) -> str:
    return (
        f"# {PRD_COMPLIANCE_AUDIT_TITLE}\n"
        "\n"
        f"Run ID: {bundle.run.run_id}\n"
        f"Demo/simulated disclosure: {bundle.run.data_disclosure}\n"
        "\n"
        "This summary is not a legal certification. It is a compliance review "
        "support artifact that records local MVP reporting assumptions, "
        "simulated-data status, source types, and artifact generation boundaries "
        "for review.\n"
        "\n"
        "- No real patient data is asserted.\n"
        "- No hospital integration is asserted.\n"
        "- No final compliance decision is asserted.\n"
    )


def build_assumptions_payload(bundle: ShuyuanReportingBundle) -> dict[str, object]:
    assumptions = list(_collect_assumptions(bundle))
    contribution_source_types = sorted(_contribution_source_types(bundle))
    source_types = sorted(
        {assumption.source_type for assumption in assumptions}
        | set(contribution_source_types)
    )
    return {
        "run_id": bundle.run.run_id,
        "scenario": bundle.run.scenario,
        "is_demo_data": bundle.run.is_demo_data,
        "data_disclosure": bundle.run.data_disclosure,
        "source_types": source_types,
        "contribution_source_types": contribution_source_types,
        "quality_factor_assumptions": sorted(
            {
                assumption.text
                for assumption in assumptions
                if assumption.text == QUALITY_FACTOR_60_70_ASSUMPTION_CODE
            }
        ),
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
            for allocation in scheme.allocations:
                if allocation.source_assumption:
                    assumptions.append(
                        ReportAssumption(
                            category=(
                                "allocation_contribution_source:"
                                f"{allocation.participant_id}"
                            ),
                            text=allocation.source_assumption,
                            source_type=allocation.contribution_source_type,
                        )
                    )
    if bundle.daus_result is not None:
        daus_source_type = _daus_source_type(bundle.daus_result)
        assumptions.extend(
            ReportAssumption(
                category="daus",
                text=assumption,
                source_type=daus_source_type,
            )
            for assumption in getattr(bundle.daus_result, "assumptions", ())
        )
        assumptions.extend(
            ReportAssumption(
                category="daus_audit",
                text=getattr(record, "message", ""),
                source_type=getattr(record, "source_type", daus_source_type),
            )
            for record in getattr(bundle.daus_result, "audit_records", ())
            if getattr(record, "message", "")
        )
        dynamic_result = getattr(bundle.daus_result, "dynamic_shapley_result", None)
        if dynamic_result is not None:
            assumptions.append(
                ReportAssumption(
                    category="md_dshap",
                    text=(
                        "MD-DShap matrix summary: "
                        f"status={getattr(dynamic_result, 'status', '')}, "
                        f"updated={','.join(getattr(dynamic_result, 'updated_task_ids', ())) or 'none'}, "
                        f"reused={','.join(getattr(dynamic_result, 'unchanged_task_ids', ())) or 'none'}"
                    ),
                    source_type=daus_source_type,
                )
            )
    return tuple(assumptions)


def _daus_source_type(daus_result: object) -> str:
    source_types = tuple(getattr(daus_result, "source_types", ()))
    if len(source_types) == 1:
        return source_types[0]
    return "simulation"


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


class _MissingScheme:
    def __init__(
        self,
        *,
        scheme_id: str,
        scheme_name: str,
        allocator_type: str,
        status: str,
        not_applicable_reason: str,
    ) -> None:
        self.scheme_id = scheme_id
        self.scheme_name = scheme_name
        self.allocator_type = allocator_type
        self.status = status
        self.not_applicable_reason = not_applicable_reason
        self.service_fee_allocations = ()


def _simulation_rows(simulation_result: object | None) -> tuple[dict[str, str], ...]:
    if simulation_result is None:
        return (
            _scheme_row(
                _MissingScheme(
                    scheme_id="",
                    scheme_name="",
                    allocator_type="",
                    status="not_applicable",
                    not_applicable_reason="allocation simulation result not provided",
                )
            ),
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
    diagnostics = {} if allocation is None else dict(allocation.diagnostics)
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
        "contribution_source_type": (
            "" if allocation is None else allocation.contribution_source_type
        ),
        "contribution_source_label": (
            "" if allocation is None else allocation.contribution_source_label
        ),
        "source_assumption": (
            "" if allocation is None else allocation.source_assumption
        ),
        "service_fee_recipient": _service_fee_value(scheme, "recipient_id"),
        "service_fee_amount": _service_fee_value(scheme, "amount"),
        "service_fee_reason": _service_fee_value(scheme, "reason"),
        "manual_adjustment_delta": _diagnostic_value(
            diagnostics,
            "manual_adjustment_delta",
        ),
        "manual_adjustment_reason": _diagnostic_value(
            diagnostics,
            "manual_adjustment_reason",
        ),
        "manual_adjustment_approver": _diagnostic_value(
            diagnostics,
            "manual_adjustment_approver",
        ),
        "floor_amount": _diagnostic_value(diagnostics, "floor_minimum"),
        "cap_amount": _diagnostic_value(diagnostics, "cap_maximum"),
        "constraint_diagnostics": _constraint_diagnostics(scheme, diagnostics),
        "not_applicable_reason": scheme.not_applicable_reason,
    }


def _service_fee_value(scheme: object, attribute_name: str) -> str:
    service_fees = getattr(scheme, "service_fee_allocations", ())
    values = (
        _format_value(getattr(service_fee, attribute_name))
        for service_fee in service_fees
    )
    return " | ".join(value for value in values if value)


def _diagnostic_value(diagnostics: Mapping[str, object], key: str) -> str:
    value = diagnostics.get(key)
    return "" if value is None else _format_value(value)


def _constraint_diagnostics(
    scheme: object,
    diagnostics: Mapping[str, object],
) -> str:
    fragments: list[str] = [
        f"{key}: {_format_value(value)}"
        for key, value in sorted(diagnostics.items())
        if key
    ]
    if scheme.not_applicable_reason:
        fragments.append(scheme.not_applicable_reason)
    return " | ".join(fragments)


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


def _quality_report_field_lines(bundle: ShuyuanReportingBundle) -> list[str]:
    field_values = dict(bundle.quality_report_fields)
    lines: list[str] = []
    for field_key, label in QUALITY_REPORT_REQUIRED_FIELDS:
        value = field_values.get(field_key)
        if value is None:
            value = (
                "not_provided_in_demo: reporting input did not supply this "
                "field, so no real assessment fact is fabricated."
            )
        lines.append(f"- {field_key} / {label}: {value}")
    return lines


def _scheme_constraint_lines(scheme: object) -> list[str]:
    lines: list[str] = []
    service_fees = tuple(getattr(scheme, "service_fee_allocations", ()))
    if service_fees:
        lines.append("Fixed service fees:")
        for service_fee in service_fees:
            lines.append(
                "- "
                f"{service_fee.recipient_id}: {_format_value(service_fee.amount)} "
                f"({service_fee.reason})"
            )

    diagnostic_lines = []
    for allocation in getattr(scheme, "allocations", ()):
        diagnostics = dict(allocation.diagnostics)
        for key in (
            "floor_minimum",
            "cap_maximum",
            "manual_adjustment_delta",
            "manual_adjustment_reason",
            "manual_adjustment_approver",
        ):
            if key in diagnostics:
                diagnostic_lines.append(
                    f"- {allocation.participant_id} {key}: "
                    f"{_format_value(diagnostics[key])}"
                )
    if diagnostic_lines:
        lines.append("Participant floor/cap/manual adjustment diagnostics:")
        lines.extend(diagnostic_lines)
    return lines


def _allocation_detail_lines(allocation: object) -> list[str]:
    lines = [
        f"- {allocation.participant_id}: "
        f"amount {_format_value(allocation.allocated_amount)}, "
        f"share {_format_value(allocation.normalized_share)}",
        f"  - contribution_source_type: {allocation.contribution_source_type}",
    ]
    if allocation.contribution_source_label:
        lines.append(f"  - contribution_source_label: {allocation.contribution_source_label}")
    if allocation.source_assumption:
        lines.append(f"  - source_assumption: {allocation.source_assumption}")
    for key, value in sorted(dict(allocation.diagnostics).items()):
        lines.append(f"  - {key}: {_format_value(value)}")
    return lines


def _non_selected_scheme_diagnostic_lines(
    bundle: ShuyuanReportingBundle,
    selected_scheme: object,
) -> list[str]:
    simulation_result = bundle.allocation_simulation_result
    if simulation_result is None:
        return []
    lines: list[str] = []
    for scheme in simulation_result.scheme_results:
        if scheme.scheme_id == selected_scheme.scheme_id:
            continue
        if scheme.not_applicable_reason:
            lines.append(f"- {scheme.scheme_id}: {scheme.not_applicable_reason}")
    return lines


def _contribution_source_types(bundle: ShuyuanReportingBundle) -> set[str]:
    source_types: set[str] = set()
    simulation_result = bundle.allocation_simulation_result
    if simulation_result is None:
        return source_types
    for scheme in simulation_result.scheme_results:
        for allocation in scheme.allocations:
            source_types.add(allocation.contribution_source_type)
    return source_types


def _write_audit_log(
    path: Path,
    artifact_paths: Mapping[str, Path],
    bundle: ShuyuanReportingBundle,
) -> None:
    artifact_names = ", ".join(sorted(artifact_paths))
    entries = (
        AuditLogEntry(
            event_type="data_upload",
            run_id=bundle.run.run_id,
            sequence=1,
            actor_type="demo_system",
            object_type="data_source",
            object_label="supplied public reporting bundle",
            description=(
                "No real data upload occurred in this reporting run; reporting "
                "consumed supplied public result objects."
            ),
            status="not_executed_in_demo",
            assumptions=(bundle.run.data_disclosure,),
        ),
        AuditLogEntry(
            event_type="mapping_modification",
            run_id=bundle.run.run_id,
            sequence=2,
            actor_type="demo_system",
            object_type="field_mapping",
            object_label="not executed in local reporting MVP",
            description=(
                "Field mapping modification is represented by the audit schema "
                "but was not performed by reporting."
            ),
            status="not_executed_in_demo",
        ),
        AuditLogEntry(
            event_type="rule_configuration",
            run_id=bundle.run.run_id,
            sequence=3,
            actor_type="demo_system",
            object_type="rule_configuration",
            object_label="supplied upstream public contracts",
            description=(
                "Reporting records upstream rule/configuration assumptions and "
                "does not configure allocation, quality, or Shuyuan rules."
            ),
            status="not_executed_in_demo",
        ),
        AuditLogEntry(
            event_type="calculation_run",
            run_id=bundle.run.run_id,
            sequence=4,
            actor_type="demo_system",
            object_type="public_result_bundle",
            object_label="ShuyuanReportingBundle",
            description=(
                "Reporting summarized supplied public results without recomputing "
                "allocation, quality scoring, or Shuyuan metering."
            ),
            status="completed",
            assumptions=tuple(assumption.text for assumption in bundle.assumptions),
        ),
        AuditLogEntry(
            event_type="report_export",
            run_id=bundle.run.run_id,
            sequence=5,
            actor_type="demo_system",
            object_type="artifact_manifest",
            object_label="local MVP reporting artifacts",
            description=f"Exported reporting artifacts: {artifact_names}.",
            status="completed",
            artifact_name="reporting_manifest",
            path=".",
            message="Wrote local MVP reporting artifact set.",
        ),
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
