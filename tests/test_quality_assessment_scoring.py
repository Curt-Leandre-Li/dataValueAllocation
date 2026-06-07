from __future__ import annotations

import sys
from decimal import Decimal
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from quality_assessment import (
    PRIMARY_DIMENSIONS,
    QUALITY_FACTOR_60_70_ASSUMPTION,
    SECONDARY_INDICATORS_BY_DIMENSION,
    QualityAssessmentInput,
    QualityMetricScore,
    assess_quality,
)


PRIMARY_WEIGHTS = {
    "规范性": Decimal("0.20"),
    "准确性": Decimal("0.15"),
    "完整性": Decimal("0.15"),
    "唯一性": Decimal("0.10"),
    "一致性": Decimal("0.15"),
    "时效性": Decimal("0.10"),
    "可访问性": Decimal("0.15"),
}

SECONDARY_WEIGHTS = {
    "规范性": (
        Decimal("0.10"),
        Decimal("0.10"),
        Decimal("0.10"),
        Decimal("0.10"),
        Decimal("0.20"),
        Decimal("0.20"),
        Decimal("0.20"),
    ),
    "准确性": (Decimal("0.50"), Decimal("0.50")),
    "完整性": (Decimal("0.50"), Decimal("0.50")),
    "唯一性": (Decimal("0.50"), Decimal("0.50")),
    "一致性": (Decimal("0.50"), Decimal("0.50")),
    "时效性": (Decimal("1.00"),),
    "可访问性": (Decimal("1.00"),),
}


def metric_scores(default_score: Decimal = Decimal("80")) -> tuple[QualityMetricScore, ...]:
    scores: list[QualityMetricScore] = []
    for dimension in PRIMARY_DIMENSIONS:
        indicators = SECONDARY_INDICATORS_BY_DIMENSION[dimension]
        weights = SECONDARY_WEIGHTS[dimension]
        for indicator, weight in zip(indicators, weights, strict=True):
            scores.append(
                QualityMetricScore(
                    dimension_name=dimension,
                    indicator_name=indicator,
                    score=default_score,
                    weight=weight,
                    source_type="rule_check",
                    evidence="phase 3 unit test fixture",
                )
            )
    return tuple(scores)


def assessment_input(
    scores: tuple[QualityMetricScore, ...] | None = None,
    primary_weights: dict[str, Decimal] | None = None,
) -> QualityAssessmentInput:
    return QualityAssessmentInput(
        primary_weights=primary_weights or PRIMARY_WEIGHTS,
        metric_scores=scores or metric_scores(),
        assumptions=("simulated quality assessment fixture",),
    )


def test_all_seven_primary_dimensions_exist() -> None:
    assert PRIMARY_DIMENSIONS == (
        "规范性",
        "准确性",
        "完整性",
        "唯一性",
        "一致性",
        "时效性",
        "可访问性",
    )


def test_all_seventeen_secondary_indicators_exist() -> None:
    all_indicators = tuple(
        indicator
        for dimension in PRIMARY_DIMENSIONS
        for indicator in SECONDARY_INDICATORS_BY_DIMENSION[dimension]
    )

    assert all_indicators == (
        "命名规范性",
        "数据长度规范性",
        "数据精度规范性",
        "数据格式规范性",
        "元数据规范性",
        "参考数据规范性",
        "数据模型规范性",
        "数据范围准确性",
        "编码/代码准确性",
        "数据元素完整性",
        "数据记录完整性",
        "数据唯一标识程度",
        "数据冗余性",
        "相同数据一致性",
        "关联数据一致性",
        "数据记录及时性",
        "数据字段可访问性",
    )


def test_valid_two_level_weighted_score_calculation() -> None:
    scores = list(metric_scores())
    normative_scores = (
        Decimal("100"),
        Decimal("80"),
        Decimal("60"),
        Decimal("40"),
        Decimal("20"),
        Decimal("0"),
        Decimal("100"),
    )
    for index, score in enumerate(normative_scores):
        scores[index] = QualityMetricScore(
            dimension_name="规范性",
            indicator_name=SECONDARY_INDICATORS_BY_DIMENSION["规范性"][index],
            score=score,
            weight=SECONDARY_WEIGHTS["规范性"][index],
            source_type="rule_check",
            evidence="weighted calculation fixture",
        )

    result = assess_quality(assessment_input(scores=tuple(scores)))

    assert result.dimension_scores["规范性"].score == Decimal("52.00")
    assert result.total_quality_score == Decimal("74.40")
    assert result.quality_adjustment_factor == Decimal("1.0")
    assert result.adjustment_policy_code == "quality_score_threshold_v1"


def test_quality_assessment_result_exposes_60_70_factor_assumption() -> None:
    result = assess_quality(assessment_input(scores=metric_scores(Decimal("65"))))

    assert result.total_quality_score == Decimal("65.00")
    assert result.quality_adjustment_factor == Decimal("0.9")
    assert QUALITY_FACTOR_60_70_ASSUMPTION in result.assumptions
    assert any(
        "pending product approval" in assumption for assumption in result.assumptions
    )


def test_secondary_weight_sum_must_equal_one_for_each_dimension() -> None:
    scores = list(metric_scores())
    scores[0] = QualityMetricScore(
        dimension_name="规范性",
        indicator_name="命名规范性",
        score=Decimal("80"),
        weight=Decimal("0.20"),
        source_type="rule_check",
        evidence="invalid secondary weight fixture",
    )

    with pytest.raises(ValueError, match="secondary weights for 规范性 must sum to 1"):
        assess_quality(assessment_input(scores=tuple(scores)))


def test_primary_weight_sum_must_equal_one() -> None:
    invalid_weights = dict(PRIMARY_WEIGHTS)
    invalid_weights["可访问性"] = Decimal("0.10")

    with pytest.raises(ValueError, match="primary weights must sum to 1"):
        assess_quality(assessment_input(primary_weights=invalid_weights))


def test_metric_score_must_be_between_zero_and_one_hundred() -> None:
    with pytest.raises(ValueError, match="score must be between 0 and 100"):
        QualityMetricScore(
            dimension_name="规范性",
            indicator_name="命名规范性",
            score=Decimal("100.01"),
            weight=Decimal("1.0"),
            source_type="rule_check",
            evidence="invalid score fixture",
        )

    with pytest.raises(ValueError, match="score must be between 0 and 100"):
        QualityMetricScore(
            dimension_name="规范性",
            indicator_name="命名规范性",
            score=Decimal("-0.01"),
            weight=Decimal("1.0"),
            source_type="rule_check",
            evidence="invalid score fixture",
        )


def test_source_type_must_be_declared_and_supported() -> None:
    with pytest.raises(ValueError, match="source_type must be one of"):
        QualityMetricScore(
            dimension_name="规范性",
            indicator_name="命名规范性",
            score=Decimal("80"),
            weight=Decimal("1.0"),
            source_type="database_scan",
            evidence="invalid source fixture",
        )


def test_quality_assessment_module_does_not_import_allocation() -> None:
    module_root = ROOT / "src" / "quality_assessment"
    for path in module_root.rglob("*.py"):
        source = path.read_text(encoding="utf-8")
        assert "allocation" not in source
