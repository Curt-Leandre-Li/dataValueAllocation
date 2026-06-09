from __future__ import annotations

from collections.abc import Mapping, Sequence
from decimal import Decimal, InvalidOperation
from typing import Any

from allocation.contribution_inputs import ParticipantContributionInput
from allocation.simulation import (
    AllocationScheme,
    AllocationSchemeResult,
    AllocationSimulationRequest,
    run_allocation_simulation,
)


LOCAL_DEMO_DISCLOSURE = "local_demo_api_only_no_real_patient_data"
FORBIDDEN_METADATA_KEYS = frozenset(
    {"quality_score", "quality_weight", "qualityweight"}
)


def simulate_allocation(payload: Mapping[str, Any]) -> dict[str, Any]:
    scenario_id = _require_text(payload.get("scenario_id"), "scenario_id")
    record_count = _require_positive_int(payload.get("record_count"), "record_count")
    shuyuan_unit_price = _require_non_negative_decimal(
        payload.get("shuyuan_unit_price"),
        "shuyuan_unit_price",
    )
    selected_items = _require_sequence(
        payload.get("selected_shuyuan_items"),
        "selected_shuyuan_items",
    )
    participants_payload = _require_sequence(payload.get("participants"), "participants")
    if not participants_payload:
        raise ValueError("participants must include at least one item.")

    selected_shuyuan_cost = sum(_item_shuyuan_cost(item) for item in selected_items)
    total_shuyuan = selected_shuyuan_cost * Decimal(record_count)
    estimated_revenue_pool = total_shuyuan * shuyuan_unit_price
    source_pool = estimated_revenue_pool * Decimal("0.30")
    processor_pool = estimated_revenue_pool * Decimal("0.40")
    application_pool = estimated_revenue_pool * Decimal("0.30")

    participant_inputs = tuple(
        _participant_input(participant)
        for participant in participants_payload
    )
    schemes = _allocation_schemes(participants_payload)
    result = run_allocation_simulation(
        AllocationSimulationRequest(
            participant_inputs=participant_inputs,
            total_amount=source_pool,
            schemes=schemes,
            assumptions=(
                "Local demo API wraps existing allocation simulation contracts.",
                "No upload parsing, persistence, external API, or production pricing is performed.",
            ),
        )
    )

    scheme_payloads = tuple(_scheme_payload(scheme) for scheme in result.scheme_results)
    status = (
        "applicable"
        if any(scheme["status"] == "applicable" for scheme in scheme_payloads)
        else "not_applicable"
    )

    return {
        "status": status,
        "scenario_id": scenario_id,
        "metrics": {
            "participant_count": len(participant_inputs),
            "selected_shuyuan_cost": _decimal_text(selected_shuyuan_cost),
            "total_shuyuan": _decimal_text(total_shuyuan),
            "estimated_revenue_pool": _decimal_text(estimated_revenue_pool),
        },
        "revenue_pools": {
            "source_pool": _decimal_text(source_pool),
            "processor_pool": _decimal_text(processor_pool),
            "application_pool": _decimal_text(application_pool),
        },
        "schemes": list(scheme_payloads),
        "diagnostics": {
            "api_boundary": "local_demo_api",
            "data_disclosure": LOCAL_DEMO_DISCLOSURE,
        },
        "data_disclosure": LOCAL_DEMO_DISCLOSURE,
    }


def _allocation_schemes(participants: Sequence[object]) -> tuple[AllocationScheme, ...]:
    contract_ratios = _contract_ratios(participants)
    schemes = [
        AllocationScheme(
            scheme_id="weighted_contribution",
            scheme_name="Weighted contribution",
            allocator_type="weighted_contribution",
            assumptions=("Uses public participant contribution values.",),
        ),
        AllocationScheme(
            scheme_id="shapley_simulation",
            scheme_name="Shapley simulation",
            allocator_type="shapley",
            assumptions=("Requires explicit field-level marginal contribution inputs.",),
        ),
    ]
    if contract_ratios:
        schemes.insert(
            1,
            AllocationScheme(
                scheme_id="contract_ratio",
                scheme_name="Contract ratio",
                allocator_type="contract_ratio",
                ratios=contract_ratios,
                assumptions=("Uses explicit local demo contract ratios.",),
            ),
        )
    return tuple(schemes)


def _contract_ratios(participants: Sequence[object]) -> dict[str, Decimal]:
    ratios: dict[str, Decimal] = {}
    for participant in participants:
        participant_mapping = _require_mapping(participant, "participant")
        if "contract_ratio" not in participant_mapping:
            return {}
        participant_id = _require_text(
            participant_mapping.get("participant_id"),
            "participant_id",
        )
        ratios[participant_id] = _require_non_negative_decimal(
            participant_mapping.get("contract_ratio"),
            "contract_ratio",
        )
    return ratios


def _participant_input(participant: object) -> ParticipantContributionInput:
    participant_mapping = _require_mapping(participant, "participant")
    metadata = dict(participant_mapping.get("metadata") or {})
    _reject_forbidden_metadata(metadata)
    return ParticipantContributionInput(
        participant_id=_require_text(
            participant_mapping.get("participant_id"),
            "participant_id",
        ),
        participant_display_name=_optional_text(
            participant_mapping.get("participant_display_name"),
            "participant_display_name",
        ),
        model_utility_score=float(
            _require_non_negative_decimal(
                participant_mapping.get("shuyuan_contribution"),
                "shuyuan_contribution",
            )
        ),
        contribution_source_type="expert_estimate",
        contribution_source_label="local demo API participant contribution",
        source_assumption=(
            "Contribution value is supplied by the local demo UI request."
        ),
        metadata=metadata,
    )


def _scheme_payload(scheme: AllocationSchemeResult) -> dict[str, Any]:
    return {
        "scheme_id": scheme.scheme_id,
        "scheme_name": scheme.scheme_name,
        "allocator_type": scheme.allocator_type,
        "status": scheme.status,
        "total_allocated": _decimal_text(scheme.total_allocated),
        "assumptions": list(scheme.assumptions),
        "not_applicable_reason": scheme.not_applicable_reason,
        "allocations": [
            {
                "participant_id": allocation.participant_id,
                "participant_display_name": allocation.participant_display_name,
                "raw_contribution": _decimal_text(allocation.raw_contribution),
                "normalized_share": _decimal_text(allocation.normalized_share),
                "allocated_amount": _decimal_text(allocation.allocated_amount),
                "contribution_source_type": allocation.contribution_source_type,
                "contribution_source_label": allocation.contribution_source_label,
                "source_assumption": allocation.source_assumption,
            }
            for allocation in scheme.allocations
        ],
    }


def _item_shuyuan_cost(item: object) -> Decimal:
    item_mapping = _require_mapping(item, "selected_shuyuan_item")
    return _require_non_negative_decimal(
        item_mapping.get("shuyuan_cost"),
        "shuyuan_cost",
    )


def _require_mapping(value: object, field_name: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ValueError(f"{field_name} must be an object.")
    return value


def _require_sequence(value: object, field_name: str) -> tuple[object, ...]:
    if isinstance(value, str) or not isinstance(value, Sequence):
        raise ValueError(f"{field_name} must be a list.")
    return tuple(value)


def _require_text(value: object, field_name: str) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be text.")
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f"{field_name} is required.")
    return cleaned


def _optional_text(value: object, field_name: str) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be text.")
    return value.strip()


def _require_positive_int(value: object, field_name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{field_name} must be a positive integer.")
    if value <= 0:
        raise ValueError(f"{field_name} must be a positive integer.")
    return value


def _require_non_negative_decimal(value: object, field_name: str) -> Decimal:
    decimal_value = _to_decimal(value, field_name)
    if decimal_value < 0:
        raise ValueError(f"{field_name} must be non-negative.")
    return decimal_value


def _to_decimal(value: object, field_name: str) -> Decimal:
    if value is None or isinstance(value, bool):
        raise ValueError(f"{field_name} must be a valid Decimal.")
    try:
        decimal_value = value if isinstance(value, Decimal) else Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError(f"{field_name} must be a valid Decimal.") from exc
    if not decimal_value.is_finite():
        raise ValueError(f"{field_name} must be a finite Decimal.")
    return decimal_value


def _reject_forbidden_metadata(value: object) -> None:
    if isinstance(value, Mapping):
        for key, nested_value in value.items():
            if isinstance(key, str) and key in FORBIDDEN_METADATA_KEYS:
                raise ValueError(f"{key} must not be supplied in local demo API metadata.")
            _reject_forbidden_metadata(nested_value)
    elif isinstance(value, (tuple, list)):
        for nested_value in value:
            _reject_forbidden_metadata(nested_value)


def _decimal_text(value: Decimal | None) -> str:
    if value is None:
        return ""
    return format(value, "f")
