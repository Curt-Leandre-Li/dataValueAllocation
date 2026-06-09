from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from itertools import combinations
from math import factorial

from .schemas import (
    DAUSUtilityConfig,
    SubjectUtilityResult,
    UtilityComputationInput,
)


def score_to_factor(score: Decimal, config: DAUSUtilityConfig) -> Decimal:
    return score / config.score_factor_scale


def build_participant_vector(
    contribution_input: UtilityComputationInput,
    config: DAUSUtilityConfig,
) -> SubjectUtilityResult:
    signal_factors = {
        signal.signal_name: score_to_factor(signal.score, config)
        for signal in contribution_input.adjustment_signals
    }
    adjusted_utility = contribution_input.measured_contribution_units
    adjusted_utility *= contribution_input.context_factor
    for factor in signal_factors.values():
        adjusted_utility *= factor
    return SubjectUtilityResult(
        participant_id=contribution_input.participant_id,
        role=contribution_input.role,
        measured_shuyuan=contribution_input.measured_contribution_units,
        adjusted_shuyuan=adjusted_utility,
        daus_score=adjusted_utility,
        contribution_share=Decimal("0"),
        quality_factor=signal_factors.get("quality", Decimal("1")),
        scenario_factor=contribution_input.context_factor,
        coverage_factor=signal_factors.get("coverage", Decimal("1")),
        scarcity_factor=signal_factors.get("scarcity", Decimal("1")),
        sample_factor=signal_factors.get("sample", Decimal("1")),
        contribution_source_type=contribution_input.contribution_source_type,
        confidence_level=contribution_input.confidence_level,
        evidence=contribution_input.evidence,
        model_contribution_score=contribution_input.model_contribution_score,
        expert_score=contribution_input.expert_score,
    )


def coalition_utility(
    vectors: tuple[SubjectUtilityResult, ...],
    participant_ids: frozenset[str],
    config: DAUSUtilityConfig,
) -> Decimal:
    if not participant_ids:
        return Decimal("0")
    base_utility = sum(
        vector.adjusted_utility
        for vector in vectors
        if vector.participant_id in participant_ids
    )
    return base_utility * (Decimal("1") + config.interaction_bonus) - config.risk_penalty


def calculate_shapley_scores(
    vectors: tuple[SubjectUtilityResult, ...],
    config: DAUSUtilityConfig,
) -> dict[str, Decimal]:
    participant_ids = tuple(vector.participant_id for vector in vectors)
    participant_count = len(participant_ids)
    if participant_count == 0:
        return {}

    denominator = Decimal(factorial(participant_count))
    scores = {participant_id: Decimal("0") for participant_id in participant_ids}
    for participant_id in participant_ids:
        others = tuple(item for item in participant_ids if item != participant_id)
        for subset_size in range(len(others) + 1):
            for subset in combinations(others, subset_size):
                coalition = frozenset(subset)
                coalition_with_participant = coalition | {participant_id}
                weight = Decimal(
                    factorial(subset_size)
                    * factorial(participant_count - subset_size - 1)
                ) / denominator
                marginal_contribution = coalition_utility(
                    vectors,
                    coalition_with_participant,
                    config,
                ) - coalition_utility(vectors, coalition, config)
                scores[participant_id] += weight * marginal_contribution
    return scores


def apply_scores_to_vectors(
    vectors: tuple[SubjectUtilityResult, ...],
    scores: dict[str, Decimal],
) -> tuple[SubjectUtilityResult, ...]:
    total_score = sum(scores.values())
    if total_score <= 0:
        return tuple(
            replace(
                vector,
                daus_score=scores.get(vector.participant_id, Decimal("0")),
                contribution_share=Decimal("0"),
            )
            for vector in vectors
        )
    return tuple(
        replace(
            vector,
            daus_score=scores[vector.participant_id],
            contribution_share=scores[vector.participant_id] / total_score,
        )
        for vector in vectors
    )
