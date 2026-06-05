from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable, Mapping
from typing import Any

from token_weighting.schemas import (
    ParticipantTokenContribution,
    WeightedMedicalToken,
)


def aggregate_weighted_tokens(
    weighted_tokens: Iterable[WeightedMedicalToken],
    participant_display_names: Mapping[str, str] | None = None,
) -> tuple[ParticipantTokenContribution, ...]:
    display_names = participant_display_names or {}
    grouped_tokens: dict[str, list[WeightedMedicalToken]] = defaultdict(list)

    for weighted_token in weighted_tokens:
        grouped_tokens[weighted_token.token.participant_id].append(weighted_token)

    return tuple(
        _build_participant_contribution(
            participant_id=participant_id,
            weighted_tokens=grouped_tokens[participant_id],
            participant_display_name=display_names.get(participant_id, ""),
        )
        for participant_id in sorted(grouped_tokens)
    )


def _build_participant_contribution(
    participant_id: str,
    weighted_tokens: list[WeightedMedicalToken],
    participant_display_name: str,
) -> ParticipantTokenContribution:
    total_token_weight = sum(token.token_weight for token in weighted_tokens)

    return ParticipantTokenContribution(
        participant_id=participant_id,
        participant_display_name=participant_display_name,
        total_token_weight=total_token_weight,
        sample_count=max(token.token.sample_count for token in weighted_tokens),
        feature_count=len(weighted_tokens),
        model_utility_score=total_token_weight,
        metadata=_build_debug_metadata(weighted_tokens),
    )


def _build_debug_metadata(
    weighted_tokens: list[WeightedMedicalToken],
) -> dict[str, Any]:
    return {
        "medical_domains": tuple(
            sorted({token.token.medical_domain for token in weighted_tokens})
        ),
        "token_ids": tuple(sorted(token.token.token_id for token in weighted_tokens)),
    }
