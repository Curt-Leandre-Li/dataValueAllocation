from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Mapping


REPORT_SOURCE_TYPES = frozenset(
    {
        "contract_assumption",
        "demo_fixture",
        "expert_config",
        "expert_estimate",
        "model_import",
        "public_result",
        "reporting_input",
        "rule_check",
    }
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
    artifact_name: str
    path: str
    run_id: str
    message: str

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "event_type",
            _require_text(self.event_type, "event_type"),
        )
        object.__setattr__(
            self,
            "artifact_name",
            _require_text(self.artifact_name, "artifact_name"),
        )
        object.__setattr__(self, "path", _require_text(self.path, "path"))
        object.__setattr__(self, "run_id", _require_text(self.run_id, "run_id"))
        object.__setattr__(self, "message", _require_text(self.message, "message"))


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
    selected_scheme_id: str = ""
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
