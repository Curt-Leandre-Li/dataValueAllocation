from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from typing import Any, Mapping


PRIMARY_DIMENSIONS = (
    "规范性",
    "准确性",
    "完整性",
    "唯一性",
    "一致性",
    "时效性",
    "可访问性",
)

SECONDARY_INDICATORS_BY_DIMENSION = {
    "规范性": (
        "命名规范性",
        "数据长度规范性",
        "数据精度规范性",
        "数据格式规范性",
        "元数据规范性",
        "参考数据规范性",
        "数据模型规范性",
    ),
    "准确性": (
        "数据范围准确性",
        "编码/代码准确性",
    ),
    "完整性": (
        "数据元素完整性",
        "数据记录完整性",
    ),
    "唯一性": (
        "数据唯一标识程度",
        "数据冗余性",
    ),
    "一致性": (
        "相同数据一致性",
        "关联数据一致性",
    ),
    "时效性": ("数据记录及时性",),
    "可访问性": ("数据字段可访问性",),
}

QUALITY_SCORE_SOURCE_TYPES = frozenset(
    {"rule_check", "expert_estimate", "demo_fixture"}
)

QUALITY_FACTOR_POLICY_CODE = "quality_score_threshold_v1"
QUALITY_FACTOR_60_70_ASSUMPTION = (
    "implementation_assumption_pending_product_approval"
)
QUALITY_FACTOR_60_70_ASSUMPTION_TEXT = (
    "60 <= total_quality_score < 70 -> 0.9 is an implementation assumption "
    "pending product approval; the PRD examples do not explicitly define this band."
)


def require_text(value: str, field_name: str) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be text.")
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f"{field_name} is required.")
    return cleaned


def to_decimal(value: Any, field_name: str) -> Decimal:
    if isinstance(value, bool):
        raise ValueError(f"{field_name} must be a valid Decimal.")
    try:
        decimal_value = value if isinstance(value, Decimal) else Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError(f"{field_name} must be a valid Decimal.") from exc
    if not decimal_value.is_finite():
        raise ValueError(f"{field_name} must be a finite Decimal.")
    return decimal_value


def require_source_type(source_type: str) -> str:
    cleaned = require_text(source_type, "source_type")
    if cleaned not in QUALITY_SCORE_SOURCE_TYPES:
        allowed = ", ".join(sorted(QUALITY_SCORE_SOURCE_TYPES))
        raise ValueError(f"source_type must be one of: {allowed}.")
    return cleaned


def normalize_assumptions(assumptions: tuple[str, ...] | list[str]) -> tuple[str, ...]:
    if isinstance(assumptions, str) or not isinstance(assumptions, (tuple, list)):
        raise ValueError("assumptions must be a tuple or list of text items.")
    normalized = tuple(require_text(assumption, "assumption") for assumption in assumptions)
    if not normalized:
        raise ValueError("assumptions must include at least one explicit item.")
    return normalized


def normalize_optional_assumptions(
    assumptions: tuple[str, ...] | list[str],
) -> tuple[str, ...]:
    if isinstance(assumptions, str) or not isinstance(assumptions, (tuple, list)):
        raise ValueError("assumptions must be a tuple or list of text items.")
    return tuple(require_text(assumption, "assumption") for assumption in assumptions)


def reject_compliance_multiplier(policy_code: str) -> None:
    normalized = policy_code.lower().replace("-", "_").replace(" ", "_")
    if "compliance" in normalized and (
        "risk" in normalized or "multiplier" in normalized
    ):
        raise ValueError("compliance risk must not be used as a pricing multiplier.")


@dataclass(frozen=True, slots=True)
class QualityDimension:
    name: str
    description: str = ""

    def __post_init__(self) -> None:
        object.__setattr__(self, "name", require_text(self.name, "name"))
        if self.description:
            object.__setattr__(self, "description", self.description.strip())


@dataclass(frozen=True, slots=True)
class QualitySubIndicator:
    dimension_name: str
    indicator_name: str
    description: str = ""

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "dimension_name",
            require_text(self.dimension_name, "dimension_name"),
        )
        object.__setattr__(
            self,
            "indicator_name",
            require_text(self.indicator_name, "indicator_name"),
        )
        if self.description:
            object.__setattr__(self, "description", self.description.strip())


@dataclass(frozen=True, slots=True)
class QualityMetricScore:
    dimension_name: str
    indicator_name: str
    score: Decimal
    weight: Decimal
    source_type: str
    evidence: str

    def __post_init__(self) -> None:
        score = to_decimal(self.score, "score")
        if score < 0 or score > 100:
            raise ValueError("score must be between 0 and 100.")

        weight = to_decimal(self.weight, "weight")
        if weight < 0:
            raise ValueError("weight must be non-negative.")

        object.__setattr__(
            self,
            "dimension_name",
            require_text(self.dimension_name, "dimension_name"),
        )
        object.__setattr__(
            self,
            "indicator_name",
            require_text(self.indicator_name, "indicator_name"),
        )
        object.__setattr__(self, "score", score)
        object.__setattr__(self, "weight", weight)
        object.__setattr__(self, "source_type", require_source_type(self.source_type))
        object.__setattr__(self, "evidence", require_text(self.evidence, "evidence"))


@dataclass(frozen=True, slots=True)
class QualityIssue:
    code: str
    message: str
    severity: str = "info"

    def __post_init__(self) -> None:
        object.__setattr__(self, "code", require_text(self.code, "code"))
        object.__setattr__(self, "message", require_text(self.message, "message"))
        object.__setattr__(self, "severity", require_text(self.severity, "severity"))


@dataclass(frozen=True, slots=True)
class QualityDimensionScore:
    dimension_name: str
    score: Decimal
    weight: Decimal
    metric_scores: tuple[QualityMetricScore, ...]

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "dimension_name",
            require_text(self.dimension_name, "dimension_name"),
        )
        object.__setattr__(self, "score", to_decimal(self.score, "score"))
        object.__setattr__(self, "weight", to_decimal(self.weight, "weight"))
        object.__setattr__(self, "metric_scores", tuple(self.metric_scores))


@dataclass(frozen=True, slots=True)
class QualityAdjustmentRecommendation:
    total_quality_score: Decimal
    factor: Decimal
    policy_code: str
    source_type: str
    assumptions: tuple[str, ...] | list[str] = ()

    def __post_init__(self) -> None:
        total_quality_score = to_decimal(
            self.total_quality_score,
            "total_quality_score",
        )
        if total_quality_score < 0 or total_quality_score > 100:
            raise ValueError("total_quality_score must be between 0 and 100.")

        factor = to_decimal(self.factor, "quality_adjustment_factor")
        if factor <= 0:
            raise ValueError("quality_adjustment_factor must be positive.")

        policy_code = require_text(self.policy_code, "policy_code")
        reject_compliance_multiplier(policy_code)

        object.__setattr__(self, "total_quality_score", total_quality_score)
        object.__setattr__(self, "factor", factor)
        object.__setattr__(self, "policy_code", policy_code)
        object.__setattr__(self, "source_type", require_source_type(self.source_type))
        object.__setattr__(
            self,
            "assumptions",
            normalize_optional_assumptions(self.assumptions),
        )


@dataclass(frozen=True, slots=True)
class QualityAssessmentInput:
    primary_weights: Mapping[str, Decimal]
    metric_scores: tuple[QualityMetricScore, ...]
    assumptions: tuple[str, ...] | list[str] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        object.__setattr__(self, "primary_weights", dict(self.primary_weights))
        object.__setattr__(self, "metric_scores", tuple(self.metric_scores))
        object.__setattr__(
            self,
            "assumptions",
            normalize_assumptions(self.assumptions),
        )


@dataclass(frozen=True, slots=True)
class QualityAssessmentResult:
    total_quality_score: Decimal
    dimension_scores: Mapping[str, QualityDimensionScore]
    quality_adjustment_factor: Decimal
    adjustment_policy_code: str
    adjustment_source_type: str
    assumptions: tuple[str, ...]
    issues: tuple[QualityIssue, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "total_quality_score",
            to_decimal(self.total_quality_score, "total_quality_score"),
        )
        object.__setattr__(self, "dimension_scores", dict(self.dimension_scores))
        object.__setattr__(
            self,
            "quality_adjustment_factor",
            to_decimal(self.quality_adjustment_factor, "quality_adjustment_factor"),
        )
        object.__setattr__(
            self,
            "adjustment_policy_code",
            require_text(self.adjustment_policy_code, "adjustment_policy_code"),
        )
        object.__setattr__(
            self,
            "adjustment_source_type",
            require_source_type(self.adjustment_source_type),
        )
        object.__setattr__(self, "assumptions", normalize_assumptions(self.assumptions))
        object.__setattr__(self, "issues", tuple(self.issues))
