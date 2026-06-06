from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable, Mapping
from decimal import Decimal
from typing import Any
import warnings

from .schemas import (
    ParticipantShuyuanContribution,
    ShuyuanMeasurementResult,
    WeightedMedicalShuyuan,
)


def aggregate_measurement_results(
    measurement_results: Iterable[ShuyuanMeasurementResult],
) -> tuple[ParticipantShuyuanContribution, ...]:
    grouped_results: dict[str, list[ShuyuanMeasurementResult]] = defaultdict(list)

    for result in measurement_results:
        grouped_results[result.participant_id].append(result)

    return tuple(
        _build_measured_participant_contribution(grouped_results[participant_id])
        for participant_id in sorted(grouped_results)
    )


def _build_measured_participant_contribution(
    measurement_results: list[ShuyuanMeasurementResult],
) -> ParticipantShuyuanContribution:
    first_result = measurement_results[0]
    total_measured_shuyuan_cost = sum(
        (
            result.measured_shuyuan_cost
            for result in measurement_results
        ),
        Decimal("0"),
    )

    return ParticipantShuyuanContribution(
        participant_id=first_result.participant_id,
        participant_display_name=first_result.participant_display_name,
        total_measured_shuyuan_cost=total_measured_shuyuan_cost,
        sample_count=max(result.sample_count for result in measurement_results),
        feature_count=len(measurement_results),
        model_utility_score=total_measured_shuyuan_cost,
        metadata=_build_measurement_metadata(measurement_results),
    )


def _build_measurement_metadata(
    measurement_results: list[ShuyuanMeasurementResult],
) -> dict[str, Any]:
    return {
        "contribution_value_name": "measured_shuyuan_cost",
        "standard_field_codes": tuple(
            sorted(result.standard_field_code for result in measurement_results)
        ),
    }


def aggregate_weighted_shuyuan(
    weighted_shuyuan: Iterable[WeightedMedicalShuyuan],
    participant_display_names: Mapping[str, str] | None = None,
) -> tuple[ParticipantShuyuanContribution, ...]:
    warnings.warn(
        "aggregate_weighted_shuyuan() is deprecated; use aggregate_measurement_results().",
        DeprecationWarning,
        stacklevel=2,
    )
    display_names = participant_display_names or {}
    grouped_shuyuan: dict[str, list[WeightedMedicalShuyuan]] = defaultdict(list)

    for weighted_item in weighted_shuyuan:
        grouped_shuyuan[weighted_item.shuyuan.participant_id].append(weighted_item)

    return tuple(
        _build_legacy_participant_contribution(
            participant_id=participant_id,
            weighted_shuyuan=grouped_shuyuan[participant_id],
            participant_display_name=display_names.get(participant_id, ""),
        )
        for participant_id in sorted(grouped_shuyuan)
    )


def _build_legacy_participant_contribution(
    participant_id: str,
    weighted_shuyuan: list[WeightedMedicalShuyuan],
    participant_display_name: str,
) -> ParticipantShuyuanContribution:
    total_shuyuan_weight = sum(
        (
            Decimal(str(weighted_item.shuyuan_weight))
            for weighted_item in weighted_shuyuan
        ),
        Decimal("0"),
    )

    return ParticipantShuyuanContribution(
        participant_id=participant_id,
        participant_display_name=participant_display_name,
        total_measured_shuyuan_cost=total_shuyuan_weight,
        sample_count=max(
            weighted_item.shuyuan.sample_count for weighted_item in weighted_shuyuan
        ),
        feature_count=len(weighted_shuyuan),
        model_utility_score=total_shuyuan_weight,
        metadata=_build_legacy_debug_metadata(weighted_shuyuan),
    )


def _build_legacy_debug_metadata(
    weighted_shuyuan: list[WeightedMedicalShuyuan],
) -> dict[str, Any]:
    return {
        "medical_domains": tuple(
            sorted(
                {
                    weighted_item.shuyuan.medical_domain
                    for weighted_item in weighted_shuyuan
                }
            )
        ),
        "shuyuan_ids": tuple(
            sorted(weighted_item.shuyuan.shuyuan_id for weighted_item in weighted_shuyuan)
        ),
    }
