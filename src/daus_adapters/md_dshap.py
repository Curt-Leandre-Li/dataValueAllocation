from __future__ import annotations

from decimal import Decimal
from typing import Mapping

try:
    from allocation.simulation import ALLOCATOR_SHAPLEY, AllocationScheme
except ModuleNotFoundError as exc:
    if exc.name != "allocation":
        raise
    from src.allocation.simulation import ALLOCATOR_SHAPLEY, AllocationScheme

try:
    from daus import (
        DYNAMIC_SHAPLEY_STATUS_APPLICABLE,
        DynamicShapleyResult,
        DynamicShapleyTask,
    )
except ModuleNotFoundError as exc:
    if exc.name != "daus":
        raise
    from src.daus import (
        DYNAMIC_SHAPLEY_STATUS_APPLICABLE,
        DynamicShapleyResult,
        DynamicShapleyTask,
    )

from .schemas import MDDShapTaskEvidence


def md_dshap_task_evidence_to_dynamic_task(
    evidence: MDDShapTaskEvidence,
) -> DynamicShapleyTask:
    return DynamicShapleyTask(
        task_id=evidence.task_id,
        task_label=evidence.task_label,
        participant_ids=evidence.participant_ids,
        utility_by_coalition=evidence.utility_by_coalition,
        task_weight=evidence.task_weight,
        source_type=evidence.contribution_source_type,
        evidence=evidence.evidence,
        assumptions=evidence.assumptions,
    )


def md_dshap_result_to_marginal_contributions(
    result: DynamicShapleyResult,
) -> dict[str, Decimal]:
    if result.status != DYNAMIC_SHAPLEY_STATUS_APPLICABLE:
        return {}
    return dict(result.aggregated_contributions)


def md_dshap_result_to_allocation_scheme(
    result: DynamicShapleyResult,
    *,
    scheme_id: str = "shapley_simulation",
    scheme_name: str = "MD-DShap contribution matrix",
    assumptions: tuple[str, ...] | list[str] = (),
) -> AllocationScheme:
    marginal_contributions: Mapping[str, Decimal] | None = None
    if result.status == DYNAMIC_SHAPLEY_STATUS_APPLICABLE:
        marginal_contributions = md_dshap_result_to_marginal_contributions(result)
    return AllocationScheme(
        scheme_id=scheme_id,
        scheme_name=scheme_name,
        allocator_type=ALLOCATOR_SHAPLEY,
        marginal_contributions=marginal_contributions,
        assumptions=(
            *tuple(assumptions),
            "Medical Data Unit Dynamic Shapley Matrix (MD-DShap) supplied allocation-ready marginal contributions.",
            *result.assumptions,
        ),
    )
