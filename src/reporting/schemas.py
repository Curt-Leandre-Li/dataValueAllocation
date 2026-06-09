from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Mapping


REPORT_SOURCE_TYPES = frozenset(
    {
        "contract_assumption",
        "contract_agreement",
        "demo_fixture",
        "expert_config",
        "expert_estimate",
        "measured_data",
        "model_import",
        "public_result",
        "reporting_input",
        "rule_check",
        "simulation",
    }
)

PRD_SIMULATION_REPORT_TITLE = "《医疗数据价值与收益分配模拟分析报告》"
PRD_QUALITY_REPORT_TITLE = "《医疗数据质量评估报告》"
PRD_SHUYUAN_METERING_TITLE = "《数元计量与计价说明》"
PRD_ALLOCATION_CONFIRMATION_TITLE = "《收益分配计算确认书》"
PRD_COMPLIANCE_AUDIT_TITLE = "《数据合规流通审计摘要》"

PRD_REPORT_TITLE_BY_ARTIFACT = {
    "demo_summary_report.md": PRD_SIMULATION_REPORT_TITLE,
    "quality_assessment_report.md": PRD_QUALITY_REPORT_TITLE,
    "shuyuan_metering_statement.md": PRD_SHUYUAN_METERING_TITLE,
    "allocation_confirmation_statement.md": PRD_ALLOCATION_CONFIRMATION_TITLE,
    "compliance_audit_summary.md": PRD_COMPLIANCE_AUDIT_TITLE,
}

QUALITY_REPORT_REQUIRED_FIELDS = (
    ("assessment_object", "评估对象"),
    ("assessment_purpose", "评估目的"),
    ("assessment_method", "评估方法"),
    ("assessment_scope", "评估范围"),
    ("indicator_method", "评估指标及计算方法"),
    ("implementation_process", "评估实施过程"),
    ("assessment_result", "评估结果"),
    ("quality_issue_analysis", "质量问题分析"),
    ("application_scenario", "应用场景"),
    ("report_user", "报告使用人"),
)

REQUIRED_AUDIT_EVENT_TYPES = frozenset(
    {
        "data_upload",
        "mapping_modification",
        "rule_configuration",
        "calculation_run",
        "report_export",
    }
)

AUDIT_EVENT_STATUSES = frozenset(
    {"completed", "not_executed_in_demo", "not_applicable", "failed"}
)


@dataclass(frozen=True, slots=True)
class AllocationArtifactPaths:
    metrics_json: Path
    run_summary_json: Path
    source_level_allocation_csv: Path
    demo_summary_report_md: Path


@dataclass(frozen=True, slots=True)
class ReportingArtifact:
    name: str
    path: Path
    content_type: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "name", _require_text(self.name, "name"))
        object.__setattr__(
            self,
            "content_type",
            _require_text(self.content_type, "content_type"),
        )


@dataclass(frozen=True, slots=True)
class ReportingArtifactManifest:
    artifact_paths: Mapping[str, Path]

    def __post_init__(self) -> None:
        object.__setattr__(self, "artifact_paths", dict(self.artifact_paths))

    @property
    def artifacts(self) -> tuple[ReportingArtifact, ...]:
        return tuple(
            ReportingArtifact(
                name=name,
                path=path,
                content_type=_content_type_for_name(name),
            )
            for name, path in sorted(self.artifact_paths.items())
        )


@dataclass(frozen=True, slots=True)
class ReportAssumption:
    category: str
    text: str
    source_type: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "category", _require_text(self.category, "category"))
        object.__setattr__(self, "text", _require_text(self.text, "text"))
        object.__setattr__(
            self,
            "source_type",
            _require_source_type(self.source_type),
        )


@dataclass(frozen=True, slots=True)
class AuditLogEntry:
    event_type: str
    run_id: str
    sequence: int
    actor_type: str
    object_type: str
    description: str
    status: str = "completed"
    object_id: str = ""
    object_label: str = ""
    assumptions: tuple[str, ...] | list[str] = field(default_factory=tuple)
    notes: str = ""
    artifact_name: str = ""
    path: str = ""
    message: str = ""

    def __post_init__(self) -> None:
        event_type = _require_text(self.event_type, "event_type")
        if event_type not in REQUIRED_AUDIT_EVENT_TYPES:
            allowed = ", ".join(sorted(REQUIRED_AUDIT_EVENT_TYPES))
            raise ValueError(f"event_type must be one of: {allowed}.")
        object.__setattr__(
            self,
            "event_type",
            event_type,
        )
        object.__setattr__(self, "run_id", _require_text(self.run_id, "run_id"))
        if not isinstance(self.sequence, int) or self.sequence <= 0:
            raise ValueError("sequence must be a positive integer.")
        status = _require_text(self.status, "status")
        if status not in AUDIT_EVENT_STATUSES:
            allowed = ", ".join(sorted(AUDIT_EVENT_STATUSES))
            raise ValueError(f"status must be one of: {allowed}.")
        object.__setattr__(self, "status", status)
        object.__setattr__(
            self,
            "actor_type",
            _require_text(self.actor_type, "actor_type"),
        )
        object.__setattr__(
            self,
            "object_type",
            _require_text(self.object_type, "object_type"),
        )
        object.__setattr__(
            self,
            "description",
            _require_text(self.description, "description"),
        )
        if self.object_id:
            object.__setattr__(self, "object_id", self.object_id.strip())
        if self.object_label:
            object.__setattr__(self, "object_label", self.object_label.strip())
        if not self.object_id and not self.object_label:
            raise ValueError("object_id or object_label is required.")
        object.__setattr__(
            self,
            "assumptions",
            tuple(_require_text(assumption, "assumption") for assumption in self.assumptions),
        )
        if self.notes:
            object.__setattr__(self, "notes", self.notes.strip())
        if self.artifact_name:
            object.__setattr__(self, "artifact_name", self.artifact_name.strip())
        if self.path:
            object.__setattr__(self, "path", self.path.strip())
        if self.message:
            object.__setattr__(self, "message", self.message.strip())


@dataclass(frozen=True, slots=True)
class ReportingRunInput:
    run_id: str
    scenario: str = ""
    is_demo_data: bool = True
    data_disclosure: str = "Simulated demo data only; no real patient data."

    def __post_init__(self) -> None:
        object.__setattr__(self, "run_id", _require_text(self.run_id, "run_id"))
        if self.scenario:
            object.__setattr__(self, "scenario", self.scenario.strip())
        object.__setattr__(
            self,
            "data_disclosure",
            _require_text(self.data_disclosure, "data_disclosure"),
        )


@dataclass(frozen=True, slots=True)
class ShuyuanReportingBundle:
    run: ReportingRunInput
    allocation_result: object
    quality_result: object | None = None
    shuyuan_measurement_results: tuple[object, ...] = ()
    allocation_simulation_result: object | None = None
    daus_result: object | None = None
    selected_scheme_id: str = ""
    quality_report_fields: Mapping[str, str] = field(default_factory=dict)
    assumptions: tuple[ReportAssumption, ...] | list[ReportAssumption] = field(
        default_factory=tuple
    )

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "shuyuan_measurement_results",
            tuple(self.shuyuan_measurement_results),
        )
        if self.selected_scheme_id:
            object.__setattr__(self, "selected_scheme_id", self.selected_scheme_id.strip())
        object.__setattr__(
            self,
            "quality_report_fields",
            _normalize_text_mapping(self.quality_report_fields),
        )
        object.__setattr__(self, "assumptions", tuple(self.assumptions))
        if self.allocation_result is None:
            raise ValueError("allocation_result is required.")


def _require_text(value: str, field_name: str) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be text.")
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f"{field_name} is required.")
    return cleaned


def _require_source_type(source_type: str) -> str:
    cleaned = _require_text(source_type, "source_type")
    if cleaned not in REPORT_SOURCE_TYPES:
        allowed = ", ".join(sorted(REPORT_SOURCE_TYPES))
        raise ValueError(f"source_type must be one of: {allowed}.")
    return cleaned


def _normalize_text_mapping(mapping: Mapping[str, str]) -> dict[str, str]:
    return {
        _require_text(str(key), "quality_report_field_key"): _require_text(
            value,
            "quality_report_field_value",
        )
        for key, value in dict(mapping).items()
    }


def _content_type_for_name(name: str) -> str:
    if name.endswith(".json"):
        return "application/json"
    if name.endswith(".jsonl"):
        return "application/jsonl"
    if name.endswith(".csv"):
        return "text/csv"
    if name.endswith(".md"):
        return "text/markdown"
    return "application/octet-stream"
