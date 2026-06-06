from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from typing import Any, Mapping


SCENARIO_SOURCE_TYPES = frozenset(
    {"expert_config", "model_import", "contract_assumption", "demo_fixture"}
)
QUALITY_SOURCE_TYPES = frozenset(
    {"rule_check", "expert_estimate", "demo_fixture"}
)


def _require_text(value: str, field_name: str) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be text.")
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f"{field_name} is required.")
    return cleaned


def _to_decimal(value: Any, field_name: str) -> Decimal:
    if isinstance(value, bool):
        raise ValueError(f"{field_name} must be a valid Decimal.")
    try:
        decimal_value = value if isinstance(value, Decimal) else Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError(f"{field_name} must be a valid Decimal.") from exc
    if not decimal_value.is_finite():
        raise ValueError(f"{field_name} must be a finite Decimal.")
    return decimal_value


def _require_source_type(
    source_type: str,
    allowed_source_types: frozenset[str],
    field_name: str,
) -> str:
    cleaned = _require_text(source_type, field_name)
    if cleaned not in allowed_source_types:
        allowed = ", ".join(sorted(allowed_source_types))
        raise ValueError(f"{field_name} must be one of: {allowed}.")
    return cleaned


def _reject_compliance_multiplier(policy_code: str) -> None:
    normalized = policy_code.lower().replace("-", "_").replace(" ", "_")
    if "compliance" in normalized and (
        "risk" in normalized or "multiplier" in normalized
    ):
        raise ValueError("compliance risk must not be used as a pricing multiplier.")


def _normalize_assumptions(assumptions: tuple[str, ...] | list[str]) -> tuple[str, ...]:
    if isinstance(assumptions, str) or not isinstance(assumptions, (tuple, list)):
        raise ValueError("assumptions must be a tuple or list of text items.")
    normalized = tuple(_require_text(assumption, "assumption") for assumption in assumptions)
    if not normalized:
        raise ValueError("assumptions must include at least one explicit item.")
    return normalized


@dataclass(frozen=True, slots=True)
class StandardMedicalField:
    field_code: str
    display_name: str
    category: str
    description: str = ""

    def __post_init__(self) -> None:
        object.__setattr__(self, "field_code", _require_text(self.field_code, "field_code"))
        object.__setattr__(
            self,
            "display_name",
            _require_text(self.display_name, "display_name"),
        )
        object.__setattr__(self, "category", _require_text(self.category, "category"))
        if self.description:
            object.__setattr__(self, "description", self.description.strip())


@dataclass(frozen=True, slots=True)
class BaseShuyuanMapping:
    standard_field_code: str
    base_shuyuan: Decimal
    rationale: str
    configured_by: str
    evidence_level: str

    def __post_init__(self) -> None:
        base_shuyuan = _to_decimal(self.base_shuyuan, "base_shuyuan")
        if base_shuyuan < 0:
            raise ValueError("base_shuyuan must be non-negative.")

        object.__setattr__(
            self,
            "standard_field_code",
            _require_text(self.standard_field_code, "standard_field_code"),
        )
        object.__setattr__(self, "base_shuyuan", base_shuyuan)
        object.__setattr__(self, "rationale", _require_text(self.rationale, "rationale"))
        object.__setattr__(
            self,
            "configured_by",
            _require_text(self.configured_by, "configured_by"),
        )
        object.__setattr__(
            self,
            "evidence_level",
            _require_text(self.evidence_level, "evidence_level"),
        )


@dataclass(frozen=True, slots=True)
class ScenarioCoefficient:
    scenario_code: str
    standard_field_code: str
    coefficient: Decimal
    rationale: str
    source_type: str

    def __post_init__(self) -> None:
        coefficient = _to_decimal(self.coefficient, "scenario_coefficient")
        if coefficient <= 0:
            raise ValueError("scenario_coefficient must be positive.")

        object.__setattr__(
            self,
            "scenario_code",
            _require_text(self.scenario_code, "scenario_code"),
        )
        object.__setattr__(
            self,
            "standard_field_code",
            _require_text(self.standard_field_code, "standard_field_code"),
        )
        object.__setattr__(self, "coefficient", coefficient)
        object.__setattr__(self, "rationale", _require_text(self.rationale, "rationale"))
        object.__setattr__(
            self,
            "source_type",
            _require_source_type(
                self.source_type,
                SCENARIO_SOURCE_TYPES,
                "source_type",
            ),
        )

    @property
    def scenario_coefficient(self) -> Decimal:
        return self.coefficient


@dataclass(frozen=True, slots=True)
class QualityAdjustmentFactor:
    total_quality_score: Decimal | None
    factor: Decimal
    policy_code: str
    source_type: str

    def __post_init__(self) -> None:
        factor = _to_decimal(self.factor, "quality_adjustment_factor")
        if factor <= 0:
            raise ValueError("quality_adjustment_factor must be positive.")

        total_quality_score = None
        if self.total_quality_score is not None:
            total_quality_score = _to_decimal(
                self.total_quality_score,
                "total_quality_score",
            )
            if total_quality_score < 0 or total_quality_score > 100:
                raise ValueError("total_quality_score must be between 0 and 100.")

        policy_code = _require_text(self.policy_code, "policy_code")
        _reject_compliance_multiplier(policy_code)

        object.__setattr__(self, "total_quality_score", total_quality_score)
        object.__setattr__(self, "factor", factor)
        object.__setattr__(self, "policy_code", policy_code)
        object.__setattr__(
            self,
            "source_type",
            _require_source_type(
                self.source_type,
                QUALITY_SOURCE_TYPES,
                "source_type",
            ),
        )

    @property
    def quality_adjustment_factor(self) -> Decimal:
        return self.factor


@dataclass(frozen=True, slots=True)
class ShuyuanMeasurementInput:
    standard_field: StandardMedicalField
    base_mapping: BaseShuyuanMapping
    scenario_coefficient: ScenarioCoefficient
    quality_adjustment: QualityAdjustmentFactor
    assumptions: tuple[str, ...] | list[str]
    participant_id: str
    participant_display_name: str = ""
    sample_count: int = 0

    def __post_init__(self) -> None:
        field_code = self.standard_field.field_code
        if self.base_mapping.standard_field_code != field_code:
            raise ValueError("base_mapping standard_field_code must match standard_field.")
        if self.scenario_coefficient.standard_field_code != field_code:
            raise ValueError(
                "scenario_coefficient standard_field_code must match standard_field."
            )
        if self.sample_count < 0:
            raise ValueError("sample_count must be non-negative.")

        object.__setattr__(
            self,
            "assumptions",
            _normalize_assumptions(self.assumptions),
        )
        object.__setattr__(
            self,
            "participant_id",
            _require_text(self.participant_id, "participant_id"),
        )
        if self.participant_display_name:
            object.__setattr__(
                self,
                "participant_display_name",
                self.participant_display_name.strip(),
            )


@dataclass(frozen=True, slots=True)
class ShuyuanMeasurementResult:
    standard_field_code: str
    display_name: str
    participant_id: str
    participant_display_name: str
    sample_count: int
    base_shuyuan: Decimal
    scenario_coefficient: Decimal
    quality_adjustment_factor: Decimal
    measured_shuyuan_cost: Decimal
    assumptions: tuple[str, ...]
    base_rationale: str
    base_configured_by: str
    base_evidence_level: str
    scenario_code: str
    scenario_rationale: str
    scenario_source_type: str
    quality_policy_code: str
    quality_source_type: str
    total_quality_score: Decimal | None


# Deprecated Phase 1b compatibility contracts. They are retained only so
# legacy import paths can keep delegating to this package until cleanup.


@dataclass(frozen=True, slots=True, init=False)
class MedicalFieldShuyuan:
    shuyuan_id: str
    canonical_name: str
    raw_field_name: str
    medical_domain: str
    participant_id: str
    sample_count: int
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __init__(
        self,
        shuyuan_id: str | None = None,
        canonical_name: str = "",
        raw_field_name: str = "",
        medical_domain: str = "",
        participant_id: str = "",
        sample_count: int = 0,
        metadata: Mapping[str, Any] | None = None,
        **legacy_kwargs: Any,
    ) -> None:
        if shuyuan_id is None:
            shuyuan_id = legacy_kwargs.pop("token_id", None)
        if legacy_kwargs:
            unexpected = ", ".join(sorted(legacy_kwargs))
            raise TypeError(f"Unexpected field(s): {unexpected}")

        object.__setattr__(self, "shuyuan_id", shuyuan_id or "")
        object.__setattr__(self, "canonical_name", canonical_name)
        object.__setattr__(self, "raw_field_name", raw_field_name)
        object.__setattr__(self, "medical_domain", medical_domain)
        object.__setattr__(self, "participant_id", participant_id)
        object.__setattr__(self, "sample_count", sample_count)
        object.__setattr__(self, "metadata", metadata or {})

        _require_text(self.shuyuan_id, "shuyuan_id")
        _require_text(self.canonical_name, "canonical_name")
        _require_text(self.raw_field_name, "raw_field_name")
        _require_text(self.medical_domain, "medical_domain")
        _require_text(self.participant_id, "participant_id")
        if self.sample_count < 0:
            raise ValueError("sample_count must be non-negative.")

    @property
    def token_id(self) -> str:
        return self.shuyuan_id


@dataclass(frozen=True, slots=True)
class ShuyuanValueFactors:
    """Deprecated Phase 1b factor container; not the canonical MVP formula."""

    clinical_value_weight: float
    model_contribution_weight: float
    scarcity_weight: float

    def __post_init__(self) -> None:
        for field_name, value in (
            ("clinical_value_weight", self.clinical_value_weight),
            ("model_contribution_weight", self.model_contribution_weight),
            ("scarcity_weight", self.scarcity_weight),
        ):
            if value <= 0:
                raise ValueError(f"{field_name} must be positive.")

    @property
    def shuyuan_weight(self) -> float:
        return (
            self.clinical_value_weight
            * self.model_contribution_weight
            * self.scarcity_weight
        )

    @property
    def token_weight(self) -> float:
        return self.shuyuan_weight


@dataclass(frozen=True, slots=True, init=False)
class WeightedMedicalShuyuan:
    """Deprecated Phase 1b weighted item; use ShuyuanMeasurementResult."""

    shuyuan: MedicalFieldShuyuan
    value_factors: ShuyuanValueFactors

    def __init__(
        self,
        shuyuan: MedicalFieldShuyuan | None = None,
        value_factors: ShuyuanValueFactors | None = None,
        **legacy_kwargs: Any,
    ) -> None:
        if shuyuan is None:
            shuyuan = legacy_kwargs.pop("token", None)
        if value_factors is None:
            value_factors = legacy_kwargs.pop("weight_factors", None)
        if legacy_kwargs:
            unexpected = ", ".join(sorted(legacy_kwargs))
            raise TypeError(f"Unexpected field(s): {unexpected}")
        if shuyuan is None:
            raise ValueError("shuyuan is required.")
        if value_factors is None:
            raise ValueError("value_factors is required.")

        object.__setattr__(self, "shuyuan", shuyuan)
        object.__setattr__(self, "value_factors", value_factors)

    @property
    def shuyuan_weight(self) -> float:
        return self.value_factors.shuyuan_weight

    @property
    def token(self) -> MedicalFieldShuyuan:
        return self.shuyuan

    @property
    def weight_factors(self) -> ShuyuanValueFactors:
        return self.value_factors

    @property
    def token_weight(self) -> float:
        return self.shuyuan_weight


@dataclass(frozen=True, slots=True, init=False)
class ParticipantShuyuanContribution:
    participant_id: str
    participant_display_name: str
    total_measured_shuyuan_cost: Decimal
    sample_count: int
    feature_count: int
    model_utility_score: Decimal
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __init__(
        self,
        participant_id: str,
        participant_display_name: str = "",
        total_measured_shuyuan_cost: Any | None = None,
        sample_count: int = 0,
        feature_count: int = 0,
        model_utility_score: Any | None = None,
        metadata: Mapping[str, Any] | None = None,
        **legacy_kwargs: Any,
    ) -> None:
        if total_measured_shuyuan_cost is None:
            total_measured_shuyuan_cost = legacy_kwargs.pop(
                "total_shuyuan_weight",
                None,
            )
        if total_measured_shuyuan_cost is None:
            total_measured_shuyuan_cost = legacy_kwargs.pop(
                "total_token_weight",
                None,
            )
        if legacy_kwargs:
            unexpected = ", ".join(sorted(legacy_kwargs))
            raise TypeError(f"Unexpected field(s): {unexpected}")
        if total_measured_shuyuan_cost is None:
            raise ValueError("total_measured_shuyuan_cost is required.")

        total_cost = _to_decimal(
            total_measured_shuyuan_cost,
            "total_measured_shuyuan_cost",
        )
        if total_cost < 0:
            raise ValueError("total_measured_shuyuan_cost must be non-negative.")
        if model_utility_score is None:
            model_utility_score = total_cost
        utility_score = _to_decimal(model_utility_score, "model_utility_score")
        if utility_score < 0:
            raise ValueError("model_utility_score must be non-negative.")
        if sample_count < 0:
            raise ValueError("sample_count must be non-negative.")
        if feature_count < 0:
            raise ValueError("feature_count must be non-negative.")

        object.__setattr__(self, "participant_id", _require_text(participant_id, "participant_id"))
        object.__setattr__(
            self,
            "participant_display_name",
            participant_display_name.strip(),
        )
        object.__setattr__(self, "total_measured_shuyuan_cost", total_cost)
        object.__setattr__(self, "sample_count", sample_count)
        object.__setattr__(self, "feature_count", feature_count)
        object.__setattr__(self, "model_utility_score", utility_score)
        object.__setattr__(self, "metadata", metadata or {})

    @property
    def total_shuyuan_weight(self) -> Decimal:
        return self.total_measured_shuyuan_cost

    @property
    def total_token_weight(self) -> Decimal:
        return self.total_measured_shuyuan_cost
