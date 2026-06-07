from __future__ import annotations

from collections import defaultdict
from decimal import Decimal
from typing import Iterable

from .schemas import (
    PRIMARY_DIMENSIONS,
    QUALITY_FACTOR_60_70_ASSUMPTION,
    QUALITY_FACTOR_60_70_ASSUMPTION_TEXT,
    QUALITY_FACTOR_POLICY_CODE,
    SECONDARY_INDICATORS_BY_DIMENSION,
    QualityAdjustmentRecommendation,
    QualityAssessmentInput,
    QualityAssessmentResult,
    QualityDimensionScore,
    QualityMetricScore,
    reject_compliance_multiplier,
    require_source_type,
    require_text,
    to_decimal,
)


ONE = Decimal("1")
WEIGHT_TOLERANCE = Decimal("0.000001")


def _assert_sum_to_one(total: Decimal, message: str) -> None:
    if abs(total - ONE) > WEIGHT_TOLERANCE:
        raise ValueError(message)


class QualityAdjustmentPolicy:
    def __init__(self, policy_code: str = QUALITY_FACTOR_POLICY_CODE) -> None:
        policy_code = require_text(policy_code, "policy_code")
        reject_compliance_multiplier(policy_code)
        self.policy_code = policy_code

    def factor_for_score(
        self,
        total_quality_score: Decimal,
        *,
        source_type: str,
    ) -> QualityAdjustmentRecommendation:
        score = to_decimal(total_quality_score, "total_quality_score")
        if score < 0 or score > 100:
            raise ValueError("total_quality_score must be between 0 and 100.")

        if score >= Decimal("90"):
            factor = Decimal("1.1")
            assumptions: tuple[str, ...] = ()
        elif score >= Decimal("70"):
            factor = Decimal("1.0")
            assumptions = ()
        elif score >= Decimal("60"):
            factor = Decimal("0.9")
            assumptions = (
                QUALITY_FACTOR_60_70_ASSUMPTION,
                QUALITY_FACTOR_60_70_ASSUMPTION_TEXT,
            )
        else:
            factor = Decimal("0.8")
            assumptions = ()

        return QualityAdjustmentRecommendation(
            total_quality_score=score,
            factor=factor,
            policy_code=self.policy_code,
            source_type=require_source_type(source_type),
            assumptions=assumptions,
        )


def assess_quality(
    assessment_input: QualityAssessmentInput,
    *,
    adjustment_policy: QualityAdjustmentPolicy | None = None,
) -> QualityAssessmentResult:
    primary_weights = _validated_primary_weights(assessment_input.primary_weights)
    scores_by_dimension = _scores_by_dimension(assessment_input.metric_scores)

    dimension_scores: dict[str, QualityDimensionScore] = {}
    for dimension_name in PRIMARY_DIMENSIONS:
        metric_scores = scores_by_dimension[dimension_name]
        _validate_dimension_indicators(dimension_name, metric_scores)
        _assert_sum_to_one(
            sum(metric_score.weight for metric_score in metric_scores),
            f"secondary weights for {dimension_name} must sum to 1.",
        )
        dimension_score = sum(
            metric_score.score * metric_score.weight for metric_score in metric_scores
        )
        dimension_scores[dimension_name] = QualityDimensionScore(
            dimension_name=dimension_name,
            score=dimension_score,
            weight=primary_weights[dimension_name],
            metric_scores=metric_scores,
        )

    total_quality_score = sum(
        dimension_score.score * dimension_score.weight
        for dimension_score in dimension_scores.values()
    )
    policy = adjustment_policy or QualityAdjustmentPolicy()
    recommendation = policy.factor_for_score(
        total_quality_score,
        source_type=_result_source_type(assessment_input.metric_scores),
    )

    return QualityAssessmentResult(
        total_quality_score=total_quality_score,
        dimension_scores=dimension_scores,
        quality_adjustment_factor=recommendation.factor,
        adjustment_policy_code=recommendation.policy_code,
        adjustment_source_type=recommendation.source_type,
        assumptions=assessment_input.assumptions + recommendation.assumptions,
    )


def _validated_primary_weights(primary_weights: object) -> dict[str, Decimal]:
    if not isinstance(primary_weights, dict):
        primary_weights = dict(primary_weights)  # type: ignore[arg-type]

    expected = set(PRIMARY_DIMENSIONS)
    actual = set(primary_weights)
    if actual != expected:
        missing = sorted(expected - actual)
        extra = sorted(actual - expected)
        raise ValueError(
            "primary weights must be configured for the seven primary dimensions; "
            f"missing={missing}, extra={extra}."
        )

    normalized = {
        dimension_name: to_decimal(weight, "primary weight")
        for dimension_name, weight in primary_weights.items()
    }
    if any(weight < 0 for weight in normalized.values()):
        raise ValueError("primary weights must be non-negative.")
    _assert_sum_to_one(sum(normalized.values()), "primary weights must sum to 1.")
    return normalized


def _scores_by_dimension(
    metric_scores: Iterable[QualityMetricScore],
) -> dict[str, tuple[QualityMetricScore, ...]]:
    grouped: dict[str, list[QualityMetricScore]] = defaultdict(list)
    for metric_score in metric_scores:
        grouped[metric_score.dimension_name].append(metric_score)

    expected = set(PRIMARY_DIMENSIONS)
    actual = set(grouped)
    if actual != expected:
        missing = sorted(expected - actual)
        extra = sorted(actual - expected)
        raise ValueError(
            "metric scores must cover the seven primary dimensions; "
            f"missing={missing}, extra={extra}."
        )

    return {
        dimension_name: tuple(grouped[dimension_name])
        for dimension_name in PRIMARY_DIMENSIONS
    }


def _validate_dimension_indicators(
    dimension_name: str,
    metric_scores: tuple[QualityMetricScore, ...],
) -> None:
    expected = set(SECONDARY_INDICATORS_BY_DIMENSION[dimension_name])
    actual = {metric_score.indicator_name for metric_score in metric_scores}
    if actual != expected:
        missing = sorted(expected - actual)
        extra = sorted(actual - expected)
        raise ValueError(
            f"metric scores for {dimension_name} must cover configured secondary "
            f"indicators; missing={missing}, extra={extra}."
        )
    if len(actual) != len(metric_scores):
        raise ValueError(f"metric scores for {dimension_name} must not be duplicated.")


def _result_source_type(metric_scores: tuple[QualityMetricScore, ...]) -> str:
    source_types = {metric_score.source_type for metric_score in metric_scores}
    if len(source_types) == 1:
        return next(iter(source_types))
    return "expert_estimate"
