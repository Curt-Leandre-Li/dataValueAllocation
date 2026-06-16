from __future__ import annotations

from decimal import Decimal
from itertools import combinations
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from allocation import (
    AllocationParticipant,
    AllocationScheme,
    AllocationSimulationRequest,
    ParticipantContributionInput,
    ParticipantResolutionResult,
    ShapleyAllocationInput,
    ShapleyAllocator,
    AdditiveModelUtilityFunction,
    run_allocation_simulation,
)
from daus import (
    ALGORITHM_STRATEGY_MD_DSHAP,
    DAUS_MODE_DYNAMIC_SHAPLEY,
    DAUS_STATUS_APPLICABLE,
    DAUS_STATUS_NOT_APPLICABLE,
    DEFAULT_EXACT_LOCAL_SUPPORT_LIMIT,
    ContributionSignal,
    ContributionSubject,
    DAUSUtilityConfig,
    DynamicShapleyCache,
    DynamicShapleyTask,
    UtilityComputationInput,
    calculate_daus,
    calculate_dynamic_shapley_matrix,
)
from daus_adapters import md_dshap_result_to_allocation_scheme


def additive_task(
    task_id: str,
    participant_scores: dict[str, Decimal],
    *,
    task_weight: Decimal = Decimal("1"),
) -> DynamicShapleyTask:
    participant_ids = tuple(participant_scores)
    return DynamicShapleyTask(
        task_id=task_id,
        task_label=f"Task {task_id}",
        participant_ids=participant_ids,
        task_weight=task_weight,
        utility_by_coalition={
            coalition: sum(participant_scores[participant_id] for participant_id in coalition)
            for coalition in all_coalitions(participant_ids)
        },
        source_type="simulation",
        evidence="test task utility evidence",
        assumptions=("test supplies explicit task utility values",),
    )


def all_coalitions(participant_ids: tuple[str, ...]) -> tuple[tuple[str, ...], ...]:
    return tuple(
        tuple(subset)
        for size in range(len(participant_ids) + 1)
        for subset in combinations(participant_ids, size)
    )


def daus_input(participant_id: str) -> UtilityComputationInput:
    return UtilityComputationInput(
        subject=ContributionSubject(
            subject_id=participant_id,
            label=f"Participant {participant_id}",
        ),
        measured_contribution_units=Decimal("1"),
        adjustment_signals=(
            ContributionSignal("quality", Decimal("100"), "simulation", Decimal("0.8"), "fixture"),
            ContributionSignal("coverage", Decimal("100"), "simulation", Decimal("0.8"), "fixture"),
            ContributionSignal("scarcity", Decimal("100"), "simulation", Decimal("0.8"), "fixture"),
            ContributionSignal("sample", Decimal("100"), "simulation", Decimal("0.8"), "fixture"),
        ),
        contribution_source_type="simulation",
        confidence_level=Decimal("0.8"),
        evidence="DAUS input fixture",
    )


def test_md_dshap_single_task_matches_legacy_exact_shapley() -> None:
    scores = {"a": Decimal("2"), "b": Decimal("5"), "c": Decimal("3")}
    task = additive_task("oncology", scores)

    dynamic = calculate_dynamic_shapley_matrix(
        (task,),
        participant_ids=("a", "b", "c"),
        algorithm_strategy=ALGORITHM_STRATEGY_MD_DSHAP,
    )
    legacy = ShapleyAllocator().compute_raw_contributions(
        ShapleyAllocationInput(
            participant_resolution=ParticipantResolutionResult(
                participants=tuple(
                    AllocationParticipant(participant_id=participant_id)
                    for participant_id in scores
                )
            ),
            utility_function=AdditiveModelUtilityFunction(
                {participant_id: float(score) for participant_id, score in scores.items()}
            ),
        )
    )

    assert dynamic.status == "applicable"
    for participant_id, legacy_value in legacy.items():
        assert float(dynamic.aggregated_contributions[participant_id]) == pytest.approx(
            legacy_value
        )


def test_md_dshap_reuses_cached_task_column_without_changing_utility_values() -> None:
    task = additive_task("task-a", {"a": Decimal("4"), "b": Decimal("6")})
    cache = DynamicShapleyCache()
    expected_utility = task.utility(("a", "b"))

    first = calculate_dynamic_shapley_matrix(
        (task,),
        participant_ids=("a", "b"),
        cache=cache,
        algorithm_strategy=ALGORITHM_STRATEGY_MD_DSHAP,
    )
    second = calculate_dynamic_shapley_matrix(
        (task,),
        participant_ids=("a", "b"),
        cache=cache,
        algorithm_strategy=ALGORITHM_STRATEGY_MD_DSHAP,
    )

    assert task.utility(("a", "b")) == expected_utility
    assert first.updated_task_ids == ("task-a",)
    assert second.updated_task_ids == ()
    assert second.unchanged_task_ids == ("task-a",)
    assert second.cache_hits > first.cache_hits
    assert second.aggregated_contributions == first.aggregated_contributions


def test_md_dshap_incremental_player_update_keeps_unaffected_tasks_stable() -> None:
    cache = DynamicShapleyCache()
    task_a = additive_task("task-a", {"a": Decimal("4"), "b": Decimal("6")})
    task_b = additive_task("task-b", {"b": Decimal("2"), "c": Decimal("8")})
    initial = calculate_dynamic_shapley_matrix(
        (task_a, task_b),
        participant_ids=("a", "b", "c"),
        cache=cache,
        algorithm_strategy=ALGORITHM_STRATEGY_MD_DSHAP,
    )

    task_c = additive_task("task-c", {"a": Decimal("1"), "d": Decimal("9")})
    updated = calculate_dynamic_shapley_matrix(
        (task_a, task_b, task_c),
        participant_ids=("a", "b", "c", "d"),
        cache=cache,
        algorithm_strategy=ALGORITHM_STRATEGY_MD_DSHAP,
    )

    assert updated.updated_task_ids == ("task-c",)
    assert updated.unchanged_task_ids == ("task-a", "task-b")
    for participant_id in ("a", "b", "c"):
        assert updated.matrix is not None
        assert initial.matrix is not None
        assert updated.matrix.contribution(participant_id, "task-a") == (
            initial.matrix.contribution(participant_id, "task-a")
        )
    assert updated.matrix is not None
    assert updated.matrix.contribution("d", "task-a") == Decimal("0")
    assert any("updated=1" in record.message for record in updated.audit_records)


def test_md_dshap_rejects_exact_local_support_above_safety_limit() -> None:
    participant_ids = tuple(
        f"p-{index}"
        for index in range(DEFAULT_EXACT_LOCAL_SUPPORT_LIMIT + 1)
    )

    with pytest.raises(ValueError, match="exceeds safety limit"):
        DynamicShapleyTask(
            task_id="too-large",
            participant_ids=participant_ids,
            utility_by_coalition={(): Decimal("0")},
            source_type="simulation",
            evidence="oversized support fixture",
        )


def test_daus_legacy_strategy_remains_default() -> None:
    result = calculate_daus((daus_input("a"), daus_input("b")))

    assert result.algorithm_strategy == "legacy"
    assert result.used_shapley is False
    assert result.calculation_mode == "adjusted_utility"


def test_daus_md_dshap_without_tasks_is_input_insufficient() -> None:
    result = calculate_daus(
        (daus_input("a"), daus_input("b")),
        DAUSUtilityConfig(
            algorithm_strategy=ALGORITHM_STRATEGY_MD_DSHAP,
            shapley_mode="required",
        ),
    )

    assert result.status == DAUS_STATUS_NOT_APPLICABLE
    assert result.used_shapley is False
    assert result.calculation_mode == DAUS_MODE_DYNAMIC_SHAPLEY
    assert "MD-DShap requires at least one task" in result.not_applicable_reason


def test_daus_md_dshap_uses_task_matrix_without_model_contribution_score() -> None:
    task = additive_task("task-a", {"a": Decimal("4"), "b": Decimal("6")})

    result = calculate_daus(
        (daus_input("a"), daus_input("b")),
        DAUSUtilityConfig(algorithm_strategy=ALGORITHM_STRATEGY_MD_DSHAP),
        dynamic_shapley_tasks=(task,),
    )

    assert result.status == DAUS_STATUS_APPLICABLE
    assert result.used_shapley is True
    assert result.calculation_mode == DAUS_MODE_DYNAMIC_SHAPLEY
    assert result.dynamic_shapley_result is not None
    by_id = {vector.participant_id: vector for vector in result.participant_vectors}
    assert by_id["a"].daus_score == Decimal("4")
    assert by_id["b"].daus_score == Decimal("6")


def test_md_dshap_handoff_to_allocation_preserves_output_contract() -> None:
    task = additive_task("task-a", {"a": Decimal("4"), "b": Decimal("6")})
    dynamic = calculate_dynamic_shapley_matrix(
        (task,),
        participant_ids=("a", "b"),
        algorithm_strategy=ALGORITHM_STRATEGY_MD_DSHAP,
    )
    participant_inputs = (
        ParticipantContributionInput(
            participant_id="a",
            participant_display_name="Source A",
            sample_count=12,
            feature_count=3,
            model_utility_score=999,
            contribution_source_type="simulation",
            contribution_source_label="MD-DShap matrix contribution",
            source_assumption="MD-DShap audit explanation supplied by DAUS.",
        ),
        ParticipantContributionInput(
            participant_id="b",
            participant_display_name="Source B",
            sample_count=8,
            feature_count=2,
            model_utility_score=999,
            contribution_source_type="simulation",
            contribution_source_label="MD-DShap matrix contribution",
            source_assumption="MD-DShap audit explanation supplied by DAUS.",
        ),
    )
    scheme = md_dshap_result_to_allocation_scheme(dynamic)

    result = run_allocation_simulation(
        AllocationSimulationRequest(
            participant_inputs=participant_inputs,
            total_amount=Decimal("100"),
            schemes=(scheme,),
        )
    )

    shapley = result.scheme_results[0]
    by_id = {allocation.participant_id: allocation for allocation in shapley.allocations}
    assert shapley.status == "applicable"
    assert participant_inputs[0].sample_count == 12
    assert participant_inputs[0].feature_count == 3
    assert by_id["a"].participant_display_name == "Source A"
    assert by_id["a"].raw_contribution == Decimal("4")
    assert by_id["a"].normalized_share == Decimal("0.4")
    assert by_id["a"].allocated_amount == Decimal("40.0")
    assert by_id["a"].source_assumption == "MD-DShap audit explanation supplied by DAUS."
    assert "MD-DShap" in shapley.assumptions[0]
    assert "quality_score" not in ParticipantContributionInput.__dataclass_fields__
    assert "quality_weight" not in ParticipantContributionInput.__dataclass_fields__
