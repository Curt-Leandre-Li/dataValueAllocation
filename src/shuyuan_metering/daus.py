from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any
import warnings

try:
    from daus import (
        DAUS_MODE_ADJUSTED_SHUYUAN,
        DAUS_STATUS_APPLICABLE,
        DAUS_STATUS_NOT_APPLICABLE,
        DAUSContributionInput,
        DAUSParticipantVector,
        DAUSResult,
        DAUSUtilityConfig,
        calculate_daus,
        daus_result_to_contribution_input_batch,
    )
    from daus.schemas import (
        normalize_assumptions,
        normalize_source_type,
        optional_text,
        require_non_negative_decimal,
        require_text,
        to_decimal,
    )
except ModuleNotFoundError as exc:
    if exc.name != "daus":
        raise
    from src.daus import (
        DAUS_MODE_ADJUSTED_SHUYUAN,
        DAUS_STATUS_APPLICABLE,
        DAUS_STATUS_NOT_APPLICABLE,
        DAUSContributionInput,
        DAUSParticipantVector,
        DAUSResult,
        DAUSUtilityConfig,
        calculate_daus,
        daus_result_to_contribution_input_batch,
    )
    from src.daus.schemas import (
        normalize_assumptions,
        normalize_source_type,
        optional_text,
        require_non_negative_decimal,
        require_text,
        to_decimal,
    )


STATUS_APPLICABLE = DAUS_STATUS_APPLICABLE
STATUS_NOT_APPLICABLE = DAUS_STATUS_NOT_APPLICABLE
INPUT_STATUS_COMPLETE = "complete"
INPUT_STATUS_INSUFFICIENT = "input_insufficient"

FORBIDDEN_DAUS_METADATA_KEYS = frozenset(
    {"quality_score", "quality_weight", "qualityweight"}
)

_DEPRECATION_MESSAGE = (
    "shuyuan_metering.daus is deprecated compatibility only; "
    "use src.daus / daus as the canonical DAUS implementation."
)


def _warn_deprecated() -> None:
    warnings.warn(_DEPRECATION_MESSAGE, DeprecationWarning, stacklevel=2)


def _score_0_to_1(value: Any | None, field_name: str) -> Decimal | None:
    if value is None:
        return None
    score = to_decimal(value, field_name)
    if score < 0 or score > 1:
        raise ValueError(f"{field_name} must be between 0 and 1.")
    return score


def _reject_forbidden_metadata_keys(value: Any) -> None:
    if isinstance(value, Mapping):
        for key, nested_value in value.items():
            if isinstance(key, str) and key in FORBIDDEN_DAUS_METADATA_KEYS:
                raise ValueError(f"{key} must not be supplied in DAUS metadata.")
            _reject_forbidden_metadata_keys(nested_value)
    elif isinstance(value, (tuple, list)):
        for nested_value in value:
            _reject_forbidden_metadata_keys(nested_value)


@dataclass(frozen=True, slots=True)
class DausComponentWeights:
    """Deprecated compatibility object.

    The canonical DAUS formula lives in `src/daus/`. These historical component
    weights are accepted only so old callers can construct the legacy surface.
    They are not used to calculate canonical DAUS scores.
    """

    shuyuan_utility: Decimal = Decimal("0.40")
    scenario_fit: Decimal = Decimal("0.20")
    coverage: Decimal = Decimal("0.15")
    scarcity: Decimal = Decimal("0.10")
    sample_size: Decimal = Decimal("0.10")
    trust: Decimal = Decimal("0.05")

    def __post_init__(self) -> None:
        values = {
            name: to_decimal(getattr(self, name), name)
            for name in self.as_mapping()
        }
        if any(value < 0 for value in values.values()):
            raise ValueError("DAUS component weights must be non-negative.")
        if sum(values.values()) != Decimal("1"):
            raise ValueError("DAUS component weights must sum to 1.")
        for name, value in values.items():
            object.__setattr__(self, name, value)

    def as_mapping(self) -> dict[str, Decimal]:
        return {
            "shuyuan_utility": self.shuyuan_utility,
            "scenario_fit": self.scenario_fit,
            "coverage": self.coverage,
            "scarcity": self.scarcity,
            "sample_size": self.sample_size,
            "trust": self.trust,
        }


@dataclass(frozen=True, slots=True)
class DausParticipantSignalInput:
    """Deprecated participant input adapted into canonical DAUS input."""

    participant_id: str
    participant_display_name: str = ""
    total_measured_shuyuan_cost: Decimal = Decimal("0")
    sample_count: int = 0
    feature_count: int = 0
    scenario_fit_score: Decimal | None = None
    coverage_score: Decimal | None = None
    scarcity_score: Decimal | None = None
    trust_score: Decimal | None = None
    contribution_source_type: str = "expert_estimate"
    contribution_source_label: str = ""
    source_assumption: str = ""
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        total_cost = require_non_negative_decimal(
            self.total_measured_shuyuan_cost,
            "total_measured_shuyuan_cost",
        )
        if self.sample_count < 0:
            raise ValueError("sample_count must be non-negative.")
        if self.feature_count < 0:
            raise ValueError("feature_count must be non-negative.")
        metadata = dict(self.metadata)
        _reject_forbidden_metadata_keys(metadata)
        object.__setattr__(
            self,
            "participant_id",
            require_text(self.participant_id, "participant_id"),
        )
        object.__setattr__(
            self,
            "participant_display_name",
            self.participant_display_name.strip(),
        )
        object.__setattr__(self, "total_measured_shuyuan_cost", total_cost)
        object.__setattr__(
            self,
            "scenario_fit_score",
            _score_0_to_1(self.scenario_fit_score, "scenario_fit_score"),
        )
        object.__setattr__(
            self,
            "coverage_score",
            _score_0_to_1(self.coverage_score, "coverage_score"),
        )
        object.__setattr__(
            self,
            "scarcity_score",
            _score_0_to_1(self.scarcity_score, "scarcity_score"),
        )
        object.__setattr__(
            self,
            "trust_score",
            _score_0_to_1(self.trust_score, "trust_score"),
        )
        object.__setattr__(
            self,
            "contribution_source_type",
            normalize_source_type(self.contribution_source_type),
        )
        object.__setattr__(
            self,
            "contribution_source_label",
            optional_text(self.contribution_source_label, "contribution_source_label"),
        )
        object.__setattr__(
            self,
            "source_assumption",
            optional_text(self.source_assumption, "source_assumption"),
        )
        object.__setattr__(self, "metadata", metadata)


@dataclass(frozen=True, slots=True)
class DausParticipantUtility:
    participant_id: str
    participant_display_name: str
    daus_utility_score: Decimal
    component_scores: Mapping[str, Decimal]
    component_weights: DausComponentWeights
    sample_count: int
    feature_count: int
    contribution_source_type: str = "expert_estimate"
    contribution_source_label: str = ""
    source_assumption: str = ""

    def __post_init__(self) -> None:
        utility_score = require_non_negative_decimal(
            self.daus_utility_score,
            "daus_utility_score",
        )
        if self.sample_count < 0:
            raise ValueError("sample_count must be non-negative.")
        if self.feature_count < 0:
            raise ValueError("feature_count must be non-negative.")
        object.__setattr__(
            self,
            "participant_id",
            require_text(self.participant_id, "participant_id"),
        )
        object.__setattr__(
            self,
            "participant_display_name",
            self.participant_display_name.strip(),
        )
        object.__setattr__(self, "daus_utility_score", utility_score)
        object.__setattr__(
            self,
            "component_scores",
            {
                name: require_non_negative_decimal(value, name)
                for name, value in self.component_scores.items()
            },
        )
        object.__setattr__(
            self,
            "contribution_source_type",
            normalize_source_type(self.contribution_source_type),
        )
        object.__setattr__(
            self,
            "contribution_source_label",
            optional_text(self.contribution_source_label, "contribution_source_label"),
        )
        object.__setattr__(
            self,
            "source_assumption",
            optional_text(self.source_assumption, "source_assumption"),
        )


@dataclass(frozen=True, slots=True)
class DausUtilityResult:
    status: str
    input_status: str
    participant_utilities: tuple[DausParticipantUtility, ...]
    assumptions: tuple[str, ...] | list[str]
    not_applicable_reason: str = ""

    def __post_init__(self) -> None:
        if self.status not in {STATUS_APPLICABLE, STATUS_NOT_APPLICABLE}:
            raise ValueError("status must be applicable or not_applicable.")
        if self.input_status not in {
            INPUT_STATUS_COMPLETE,
            INPUT_STATUS_INSUFFICIENT,
        }:
            raise ValueError("input_status must be complete or input_insufficient.")
        reason = self.not_applicable_reason.strip()
        if self.status == STATUS_NOT_APPLICABLE and not reason:
            raise ValueError("not_applicable_reason is required.")
        object.__setattr__(self, "participant_utilities", tuple(self.participant_utilities))
        object.__setattr__(self, "assumptions", normalize_assumptions(self.assumptions))
        object.__setattr__(self, "not_applicable_reason", reason)


def build_daus_participant_utilities(
    participant_signal_inputs: Iterable[DausParticipantSignalInput],
    *,
    weights: DausComponentWeights | None = None,
    assumptions: tuple[str, ...] | list[str] = (
        "DAUS uses explicit participant-level signal inputs.",
    ),
) -> DausUtilityResult:
    _warn_deprecated()
    signals = tuple(participant_signal_inputs)
    component_weights = weights or DausComponentWeights()
    normalized_assumptions = (
        *normalize_assumptions(assumptions),
        "Legacy shuyuan_metering.daus delegates to canonical src.daus.",
    )
    if not signals:
        return _not_applicable_result(
            "at least one DAUS participant signal input is required.",
            normalized_assumptions,
        )
    duplicate_reason = _duplicate_participant_reason(signals)
    if duplicate_reason:
        raise ValueError(duplicate_reason)
    missing_reason = _missing_legacy_component_reason(signals)
    if missing_reason:
        return _not_applicable_result(missing_reason, normalized_assumptions)

    canonical_result = calculate_daus(
        tuple(_canonical_input(signal) for signal in signals),
        DAUSUtilityConfig(
            shapley_mode="disabled",
            assumptions=normalized_assumptions,
        ),
    )
    return _legacy_result_from_canonical(
        canonical_result,
        signals,
        component_weights,
        normalized_assumptions,
    )


def daus_utilities_to_contribution_input_batch(
    daus_result: DausUtilityResult,
    metadata: Mapping[str, Any] | None = None,
    constraints: Mapping[str, Any] | None = None,
):
    _warn_deprecated()
    if daus_result.status != STATUS_APPLICABLE or not daus_result.participant_utilities:
        raise ValueError("applicable DAUS utilities are required for allocation input.")
    canonical_result = _canonical_result_from_legacy(daus_result)
    canonical_batch = daus_result_to_contribution_input_batch(canonical_result)
    ContributionInputBatch = type(canonical_batch)
    return ContributionInputBatch(
        participant_inputs=canonical_batch.participant_inputs,
        metadata=dict(metadata or {}),
        constraints=dict(constraints or {}),
    )


def _canonical_input(signal: DausParticipantSignalInput) -> DAUSContributionInput:
    assert signal.scenario_fit_score is not None
    assert signal.coverage_score is not None
    assert signal.scarcity_score is not None
    assert signal.trust_score is not None
    if signal.scenario_fit_score <= 0:
        raise ValueError("scenario_fit_score must be positive for canonical DAUS.")
    return DAUSContributionInput(
        participant_id=signal.participant_id,
        role=signal.participant_display_name or signal.participant_id,
        measured_shuyuan=signal.total_measured_shuyuan_cost,
        quality_score=signal.trust_score * Decimal("100"),
        scenario_factor=signal.scenario_fit_score,
        coverage_score=signal.coverage_score * Decimal("100"),
        scarcity_score=signal.scarcity_score * Decimal("100"),
        sample_score=Decimal("100") if signal.sample_count > 0 else Decimal("0"),
        model_contribution_score=None,
        expert_score=signal.trust_score * Decimal("100"),
        contribution_source_type=signal.contribution_source_type,
        confidence_level=signal.trust_score,
        evidence=signal.contribution_source_label or signal.source_assumption or "legacy DAUS compatibility input",
        assumptions=(
            signal.source_assumption
            or "Legacy DAUS compatibility input supplied without source assumption.",
        ),
    )


def _legacy_result_from_canonical(
    canonical_result: DAUSResult,
    signals: tuple[DausParticipantSignalInput, ...],
    weights: DausComponentWeights,
    assumptions: tuple[str, ...],
) -> DausUtilityResult:
    if canonical_result.status != STATUS_APPLICABLE:
        return _not_applicable_result(
            canonical_result.not_applicable_reason,
            assumptions,
        )
    signal_by_id = {signal.participant_id: signal for signal in signals}
    return DausUtilityResult(
        status=STATUS_APPLICABLE,
        input_status=INPUT_STATUS_COMPLETE,
        participant_utilities=tuple(
            _legacy_utility_from_vector(
                vector,
                signal_by_id[vector.participant_id],
                weights,
            )
            for vector in canonical_result.participant_vectors
        ),
        assumptions=canonical_result.assumptions,
    )


def _legacy_utility_from_vector(
    vector: DAUSParticipantVector,
    signal: DausParticipantSignalInput,
    weights: DausComponentWeights,
) -> DausParticipantUtility:
    return DausParticipantUtility(
        participant_id=vector.participant_id,
        participant_display_name=signal.participant_display_name,
        daus_utility_score=vector.daus_score,
        component_scores={
            "adjusted_shuyuan": vector.adjusted_shuyuan,
            "quality_factor": vector.quality_factor,
            "scenario_factor": vector.scenario_factor,
            "coverage_factor": vector.coverage_factor,
            "scarcity_factor": vector.scarcity_factor,
            "sample_factor": vector.sample_factor,
        },
        component_weights=weights,
        sample_count=signal.sample_count,
        feature_count=signal.feature_count,
        contribution_source_type=vector.contribution_source_type,
        contribution_source_label=signal.contribution_source_label,
        source_assumption=signal.source_assumption,
    )


def _canonical_result_from_legacy(daus_result: DausUtilityResult) -> DAUSResult:
    total_score = sum(
        utility.daus_utility_score for utility in daus_result.participant_utilities
    )
    vectors = tuple(
        DAUSParticipantVector(
            participant_id=utility.participant_id,
            role=utility.participant_display_name or utility.participant_id,
            measured_shuyuan=utility.daus_utility_score,
            adjusted_shuyuan=utility.daus_utility_score,
            daus_score=utility.daus_utility_score,
            contribution_share=(
                Decimal("0")
                if total_score <= 0
                else utility.daus_utility_score / total_score
            ),
            quality_factor=Decimal("1"),
            scenario_factor=Decimal("1"),
            coverage_factor=Decimal("1"),
            scarcity_factor=Decimal("1"),
            sample_factor=Decimal("1"),
            contribution_source_type=utility.contribution_source_type,
            confidence_level=Decimal("0"),
            evidence=utility.contribution_source_label or utility.source_assumption or "legacy DAUS compatibility result",
        )
        for utility in daus_result.participant_utilities
    )
    return DAUSResult(
        status=daus_result.status,
        participant_vectors=vectors,
        total_daus_score=total_score,
        contribution_shares={
            vector.participant_id: vector.contribution_share for vector in vectors
        },
        used_shapley=False,
        calculation_mode=DAUS_MODE_ADJUSTED_SHUYUAN,
        source_types=tuple(
            sorted({utility.contribution_source_type for utility in daus_result.participant_utilities})
        ),
        assumptions=tuple(daus_result.assumptions),
        audit_records=(),
        not_applicable_reason=daus_result.not_applicable_reason,
    )


def _not_applicable_result(
    reason: str,
    assumptions: tuple[str, ...],
) -> DausUtilityResult:
    return DausUtilityResult(
        status=STATUS_NOT_APPLICABLE,
        input_status=INPUT_STATUS_INSUFFICIENT,
        participant_utilities=(),
        assumptions=assumptions,
        not_applicable_reason=reason,
    )


def _duplicate_participant_reason(
    signals: tuple[DausParticipantSignalInput, ...],
) -> str:
    participant_ids = tuple(signal.participant_id for signal in signals)
    if len(set(participant_ids)) == len(participant_ids):
        return ""
    return "participant_id values must be unique."


def _missing_legacy_component_reason(
    signals: tuple[DausParticipantSignalInput, ...],
) -> str:
    missing = sorted(
        {
            component_name
            for component_name in (
                "scenario_fit_score",
                "coverage_score",
                "scarcity_score",
                "trust_score",
            )
            for signal in signals
            if getattr(signal, component_name) is None
        }
    )
    if not missing:
        return ""
    return (
        "explicit DAUS component inputs are required by the legacy compatibility "
        f"surface; missing={missing}."
    )
