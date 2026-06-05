from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

from allocation.contribution_inputs import (
    ContributionInputBatch,
    ParticipantContributionInput,
)
from token_weighting.aggregator import aggregate_weighted_tokens
from token_weighting.schemas import (
    ParticipantTokenContribution,
    WeightedMedicalToken,
)


def to_participant_contribution_inputs(
    participant_contributions: Iterable[ParticipantTokenContribution],
) -> tuple[ParticipantContributionInput, ...]:
    return tuple(
        ParticipantContributionInput(
            participant_id=contribution.participant_id,
            participant_display_name=contribution.participant_display_name,
            sample_count=contribution.sample_count,
            feature_count=contribution.feature_count,
            model_utility_score=contribution.model_utility_score,
            metadata=dict(contribution.metadata),
        )
        for contribution in participant_contributions
    )


def to_contribution_input_batch(
    participant_contributions: Iterable[ParticipantTokenContribution],
    metadata: Mapping[str, Any] | None = None,
    constraints: Mapping[str, Any] | None = None,
) -> ContributionInputBatch:
    return ContributionInputBatch(
        participant_inputs=to_participant_contribution_inputs(
            participant_contributions
        ),
        metadata=dict(metadata or {}),
        constraints=dict(constraints or {}),
    )


def weighted_tokens_to_contribution_input_batch(
    weighted_tokens: Iterable[WeightedMedicalToken],
    participant_display_names: Mapping[str, str] | None = None,
    metadata: Mapping[str, Any] | None = None,
    constraints: Mapping[str, Any] | None = None,
) -> ContributionInputBatch:
    return to_contribution_input_batch(
        aggregate_weighted_tokens(
            weighted_tokens,
            participant_display_names=participant_display_names,
        ),
        metadata=metadata,
        constraints=constraints,
    )
