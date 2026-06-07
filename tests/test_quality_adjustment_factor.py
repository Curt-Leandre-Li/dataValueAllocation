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
    QUALITY_FACTOR_60_70_ASSUMPTION,
    QualityAdjustmentPolicy,
)


@pytest.mark.parametrize(
    ("total_score", "expected_factor"),
    (
        (Decimal("90"), Decimal("1.1")),
        (Decimal("89.99"), Decimal("1.0")),
        (Decimal("70"), Decimal("1.0")),
        (Decimal("69.99"), Decimal("0.9")),
        (Decimal("60"), Decimal("0.9")),
        (Decimal("59.99"), Decimal("0.8")),
    ),
)
def test_quality_factor_threshold_boundaries(
    total_score: Decimal,
    expected_factor: Decimal,
) -> None:
    recommendation = QualityAdjustmentPolicy().factor_for_score(
        total_score,
        source_type="rule_check",
    )

    assert recommendation.total_quality_score == total_score
    assert recommendation.factor == expected_factor
    assert recommendation.policy_code == "quality_score_threshold_v1"
    assert recommendation.source_type == "rule_check"


def test_quality_factor_prd_examples() -> None:
    policy = QualityAdjustmentPolicy()

    assert policy.factor_for_score(Decimal("90"), source_type="rule_check").factor == (
        Decimal("1.1")
    )
    assert policy.factor_for_score(Decimal("70"), source_type="rule_check").factor == (
        Decimal("1.0")
    )
    assert policy.factor_for_score(Decimal("59.99"), source_type="rule_check").factor == (
        Decimal("0.8")
    )


def test_quality_factor_60_70_assumption_is_visible() -> None:
    recommendation = QualityAdjustmentPolicy().factor_for_score(
        Decimal("69.99"),
        source_type="rule_check",
    )

    assert recommendation.factor == Decimal("0.9")
    assert QUALITY_FACTOR_60_70_ASSUMPTION in recommendation.assumptions
    assert any(
        "pending product approval" in assumption
        for assumption in recommendation.assumptions
    )


def test_quality_factor_score_must_be_in_range() -> None:
    policy = QualityAdjustmentPolicy()

    with pytest.raises(ValueError, match="total_quality_score must be between 0 and 100"):
        policy.factor_for_score(Decimal("100.01"), source_type="rule_check")

    with pytest.raises(ValueError, match="total_quality_score must be between 0 and 100"):
        policy.factor_for_score(Decimal("-0.01"), source_type="rule_check")


def test_quality_factor_source_type_validation() -> None:
    with pytest.raises(ValueError, match="source_type must be one of"):
        QualityAdjustmentPolicy().factor_for_score(
            Decimal("90"),
            source_type="database_scan",
        )


def test_compliance_risk_is_not_accepted_as_factor_multiplier() -> None:
    with pytest.raises(ValueError, match="compliance risk must not be used"):
        QualityAdjustmentPolicy(
            policy_code="compliance_risk_multiplier",
        ).factor_for_score(Decimal("95"), source_type="rule_check")
