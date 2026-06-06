from __future__ import annotations

from collections.abc import Iterable, Mapping
from pathlib import Path
import sys
from typing import Any
import warnings

try:
    from allocation.contribution_inputs import (
        ContributionInputBatch,
        ParticipantContributionInput,
    )
except ModuleNotFoundError as exc:
    if exc.name != "allocation":
        raise
    src_dir = str(Path(__file__).resolve().parents[1])
    if src_dir not in sys.path:
        sys.path.insert(0, src_dir)
    from allocation.contribution_inputs import (
        ContributionInputBatch,
        ParticipantContributionInput,
    )

from .aggregator import (
    aggregate_measurement_results,
    aggregate_weighted_shuyuan,
)
from .schemas import (
    ParticipantShuyuanContribution,
    ShuyuanMeasurementResult,
    WeightedMedicalShuyuan,
)


def to_participant_contribution_inputs(
    participant_contributions: Iterable[ParticipantShuyuanContribution],
) -> tuple[ParticipantContributionInput, ...]:
    return tuple(
        ParticipantContributionInput(
            participant_id=contribution.participant_id,
            participant_display_name=contribution.participant_display_name,
            sample_count=contribution.sample_count,
            feature_count=contribution.feature_count,
            model_utility_score=float(contribution.model_utility_score),
            metadata=dict(contribution.metadata),
        )
        for contribution in participant_contributions
    )


def to_contribution_input_batch(
    participant_contributions: Iterable[ParticipantShuyuanContribution],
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


def measurement_results_to_contribution_input_batch(
    measurement_results: Iterable[ShuyuanMeasurementResult],
    metadata: Mapping[str, Any] | None = None,
    constraints: Mapping[str, Any] | None = None,
) -> ContributionInputBatch:
    return to_contribution_input_batch(
        aggregate_measurement_results(measurement_results),
        metadata=metadata,
        constraints=constraints,
    )


def weighted_shuyuan_to_contribution_input_batch(
    weighted_shuyuan: Iterable[WeightedMedicalShuyuan],
    participant_display_names: Mapping[str, str] | None = None,
    metadata: Mapping[str, Any] | None = None,
    constraints: Mapping[str, Any] | None = None,
) -> ContributionInputBatch:
    warnings.warn(
        "weighted_shuyuan_to_contribution_input_batch() is deprecated; use "
        "measurement_results_to_contribution_input_batch().",
        DeprecationWarning,
        stacklevel=2,
    )
    return to_contribution_input_batch(
        aggregate_weighted_shuyuan(
            weighted_shuyuan,
            participant_display_names=participant_display_names,
        ),
        metadata=metadata,
        constraints=constraints,
    )
