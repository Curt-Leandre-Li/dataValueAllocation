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
from daus import (
    ALGORITHM_STRATEGY_LEGACY,
    ALGORITHM_STRATEGY_MD_DSHAP,
    DYNAMIC_SHAPLEY_STATUS_APPLICABLE,
    calculate_dynamic_shapley_matrix,
)
from daus_adapters import (
    MDDShapTaskEvidence,
    md_dshap_task_evidence_to_dynamic_task,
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
    algorithm_strategy = _algorithm_strategy(payload.get("algorithm_strategy"))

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
    schemes, md_dshap_diagnostics = _allocation_schemes(
        participants_payload,
        algorithm_strategy=algorithm_strategy,
        md_dshap_tasks_payload=payload.get("md_dshap_tasks"),
    )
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
            "algorithm_strategy": algorithm_strategy,
            "md_dshap": md_dshap_diagnostics,
        },
        "data_disclosure": LOCAL_DEMO_DISCLOSURE,
    }


def _allocation_schemes(
    participants: Sequence[object],
    *,
    algorithm_strategy: str,
    md_dshap_tasks_payload: object,
) -> tuple[tuple[AllocationScheme, ...], dict[str, object]]:
    contract_ratios = _contract_ratios(participants)
    participant_ids = tuple(
        _require_text(
            _require_mapping(participant, "participant").get("participant_id"),
            "participant_id",
        )
        for participant in participants
    )
    shapley_marginal_contributions: dict[str, Decimal] | None = None
    md_dshap_diagnostics: dict[str, object] = {
        "status": "not_requested",
        "task_count": 0,
        "updated_task_ids": [],
        "unchanged_task_ids": [],
        "cache_hits": 0,
    }
    shapley_assumptions = (
        "Requires explicit field-level marginal contribution inputs.",
    )
    if algorithm_strategy == ALGORITHM_STRATEGY_MD_DSHAP:
        task_evidence = _md_dshap_task_evidence(
            md_dshap_tasks_payload,
            participant_ids=participant_ids,
        )
        if task_evidence:
            dynamic_result = calculate_dynamic_shapley_matrix(
                tuple(
                    md_dshap_task_evidence_to_dynamic_task(evidence)
                    for evidence in task_evidence
                ),
                participant_ids=participant_ids,
                algorithm_strategy=ALGORITHM_STRATEGY_MD_DSHAP,
            )
            md_dshap_diagnostics = {
                "status": dynamic_result.status,
                "task_count": len(task_evidence),
                "updated_task_ids": list(dynamic_result.updated_task_ids),
                "unchanged_task_ids": list(dynamic_result.unchanged_task_ids),
                "cache_hits": dynamic_result.cache_hits,
            }
            if dynamic_result.status == DYNAMIC_SHAPLEY_STATUS_APPLICABLE:
                shapley_marginal_contributions = dict(
                    dynamic_result.aggregated_contributions
                )
                shapley_assumptions = (
                    "MD-DShap used explicit task-level utility evidence from the local demo request.",
                    "Contribution values are simulated demo inputs, not measured hospital integration data.",
                )
        else:
            md_dshap_diagnostics = {
                "status": "input_insufficient",
                "task_count": 0,
                "updated_task_ids": [],
                "unchanged_task_ids": [],
                "cache_hits": 0,
            }
            shapley_assumptions = (
                "MD-DShap was requested but no explicit task-level utility evidence was supplied.",
            )
    schemes = [
        AllocationScheme(
            scheme_id="weighted_contribution",
            scheme_name="Weighted contribution",
            allocator_type="weighted_contribution",
            assumptions=("Uses public participant contribution values.",),
        ),
        AllocationScheme(
            scheme_id="shapley_simulation",
            scheme_name=(
                "MD-DShap contribution matrix"
                if shapley_marginal_contributions is not None
                else "Shapley simulation"
            ),
            allocator_type="shapley",
            marginal_contributions=shapley_marginal_contributions,
            assumptions=shapley_assumptions,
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
    return tuple(schemes), md_dshap_diagnostics


def _algorithm_strategy(value: object) -> str:
    if value is None:
        return ALGORITHM_STRATEGY_LEGACY
    strategy = _require_text(value, "algorithm_strategy")
    if strategy not in {ALGORITHM_STRATEGY_LEGACY, ALGORITHM_STRATEGY_MD_DSHAP}:
        raise ValueError("algorithm_strategy must be legacy or md_dshap.")
    return strategy


def _md_dshap_task_evidence(
    value: object,
    *,
    participant_ids: tuple[str, ...],
) -> tuple[MDDShapTaskEvidence, ...]:
    if value is None:
        return ()
    tasks = _require_sequence(value, "md_dshap_tasks")
    evidence_items: list[MDDShapTaskEvidence] = []
    for task in tasks:
        task_mapping = _require_mapping(task, "md_dshap_task")
        task_participant_ids = tuple(
            _require_text(participant_id, "participant_id")
            for participant_id in _require_sequence(
                task_mapping.get("participant_ids"),
                "participant_ids",
            )
        )
        unknown = sorted(set(task_participant_ids) - set(participant_ids))
        if unknown:
            raise ValueError(f"md_dshap task contains unknown participants: {unknown}.")
        evidence_items.append(
            MDDShapTaskEvidence(
                task_id=_require_text(task_mapping.get("task_id"), "task_id"),
                task_label=_optional_text(
                    task_mapping.get("task_label"),
                    "task_label",
                ),
                participant_ids=task_participant_ids,
                utility_by_coalition=_utility_by_coalition(
                    task_mapping.get("utility_by_coalition")
                ),
                task_weight=_require_non_negative_decimal(
                    task_mapping.get("task_weight", "1"),
                    "task_weight",
                ),
                contribution_source_type="simulation",
                evidence="local demo MD-DShap task utility evidence",
                assumptions=(
                    "Local demo request supplied task-level utility values.",
                ),
            )
        )
    return tuple(evidence_items)


def _utility_by_coalition(value: object) -> dict[tuple[str, ...], Decimal]:
    rows = _require_sequence(value, "utility_by_coalition")
    utilities: dict[tuple[str, ...], Decimal] = {}
    for row in rows:
        row_mapping = _require_mapping(row, "utility_by_coalition_row")
        coalition = tuple(
            _require_text(participant_id, "participant_id")
            for participant_id in _require_sequence(
                row_mapping.get("coalition"),
                "coalition",
            )
        )
        utilities[coalition] = _require_non_negative_decimal(
            row_mapping.get("utility"),
            "utility",
        )
    return utilities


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
