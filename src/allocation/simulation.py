from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from typing import Any

from .contribution_inputs import (
    ContributionSourceType,
    ParticipantContributionInput,
    normalize_contribution_source_type,
)


STATUS_APPLICABLE = "applicable"
STATUS_NOT_APPLICABLE = "not_applicable"

ALLOCATOR_WEIGHTED_CONTRIBUTION = "weighted_contribution"
ALLOCATOR_CONTRACT_RATIO = "contract_ratio"
ALLOCATOR_SHAPLEY = "shapley"


def _require_text(value: str, field_name: str) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be text.")
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f"{field_name} is required.")
    return cleaned


def _to_decimal(value: Any, field_name: str) -> Decimal:
    if value is None or isinstance(value, bool):
        raise ValueError(f"{field_name} must be a valid Decimal.")
    try:
        decimal_value = value if isinstance(value, Decimal) else Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError(f"{field_name} must be a valid Decimal.") from exc
    if not decimal_value.is_finite():
        raise ValueError(f"{field_name} must be a finite Decimal.")
    return decimal_value


def _normalize_assumptions(assumptions: tuple[str, ...] | list[str]) -> tuple[str, ...]:
    if isinstance(assumptions, str) or not isinstance(assumptions, (tuple, list)):
        raise ValueError("assumptions must be a tuple or list of text items.")
    return tuple(_require_text(assumption, "assumption") for assumption in assumptions)


@dataclass(frozen=True, slots=True)
class FixedServiceFee:
    recipient_id: str
    amount: Decimal
    reason: str

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "recipient_id",
            _require_text(self.recipient_id, "recipient_id"),
        )
        amount = _to_decimal(self.amount, "fixed service fee amount")
        if amount < 0:
            raise ValueError("fixed service fee amount must be non-negative.")
        object.__setattr__(self, "amount", amount)
        object.__setattr__(self, "reason", _require_text(self.reason, "reason"))


@dataclass(frozen=True, slots=True)
class ServiceFeeAllocation:
    recipient_id: str
    amount: Decimal
    reason: str

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "recipient_id",
            _require_text(self.recipient_id, "recipient_id"),
        )
        amount = _to_decimal(self.amount, "service fee amount")
        if amount < 0:
            raise ValueError("service fee amount must be non-negative.")
        object.__setattr__(self, "amount", amount)
        object.__setattr__(self, "reason", _require_text(self.reason, "reason"))


@dataclass(frozen=True, slots=True)
class ParticipantFloor:
    participant_id: str
    minimum_amount: Decimal
    reason: str

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "participant_id",
            _require_text(self.participant_id, "participant_id"),
        )
        minimum_amount = _to_decimal(self.minimum_amount, "minimum_amount")
        if minimum_amount < 0:
            raise ValueError("minimum_amount must be non-negative.")
        object.__setattr__(self, "minimum_amount", minimum_amount)
        object.__setattr__(self, "reason", _require_text(self.reason, "reason"))


@dataclass(frozen=True, slots=True)
class ParticipantCap:
    participant_id: str
    maximum_amount: Decimal
    reason: str

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "participant_id",
            _require_text(self.participant_id, "participant_id"),
        )
        maximum_amount = _to_decimal(self.maximum_amount, "maximum_amount")
        if maximum_amount < 0:
            raise ValueError("maximum_amount must be non-negative.")
        object.__setattr__(self, "maximum_amount", maximum_amount)
        object.__setattr__(self, "reason", _require_text(self.reason, "reason"))


@dataclass(frozen=True, slots=True)
class ManualAdjustment:
    participant_id: str
    amount_delta: Decimal
    reason: str
    approver: str

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "participant_id",
            _require_text(self.participant_id, "participant_id"),
        )
        object.__setattr__(
            self,
            "amount_delta",
            _to_decimal(self.amount_delta, "amount_delta"),
        )
        object.__setattr__(self, "reason", _require_text(self.reason, "reason"))
        object.__setattr__(self, "approver", _require_text(self.approver, "approver"))


@dataclass(frozen=True, slots=True)
class ContractConstraintSet:
    fixed_service_fees: tuple[FixedServiceFee, ...] | list[FixedServiceFee] = ()
    floors: tuple[ParticipantFloor, ...] | list[ParticipantFloor] = ()
    caps: tuple[ParticipantCap, ...] | list[ParticipantCap] = ()
    manual_adjustments: tuple[ManualAdjustment, ...] | list[ManualAdjustment] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "fixed_service_fees", tuple(self.fixed_service_fees))
        object.__setattr__(self, "floors", tuple(self.floors))
        object.__setattr__(self, "caps", tuple(self.caps))
        object.__setattr__(self, "manual_adjustments", tuple(self.manual_adjustments))


@dataclass(frozen=True, slots=True)
class ParticipantSchemeAllocation:
    participant_id: str
    participant_display_name: str
    raw_contribution: Decimal | None
    normalized_share: Decimal
    allocated_amount: Decimal
    contribution_source_type: str = ContributionSourceType.EXPERT_ESTIMATE.value
    contribution_source_label: str = ""
    source_assumption: str = ""
    diagnostics: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "participant_id",
            _require_text(self.participant_id, "participant_id"),
        )
        if self.participant_display_name:
            object.__setattr__(
                self,
                "participant_display_name",
                self.participant_display_name.strip(),
            )
        raw_contribution = None
        if self.raw_contribution is not None:
            raw_contribution = _to_decimal(self.raw_contribution, "raw_contribution")
        object.__setattr__(self, "raw_contribution", raw_contribution)
        object.__setattr__(
            self,
            "normalized_share",
            _to_decimal(self.normalized_share, "normalized_share"),
        )
        object.__setattr__(
            self,
            "allocated_amount",
            _to_decimal(self.allocated_amount, "allocated_amount"),
        )
        object.__setattr__(
            self,
            "contribution_source_type",
            normalize_contribution_source_type(self.contribution_source_type),
        )
        if self.contribution_source_label:
            object.__setattr__(
                self,
                "contribution_source_label",
                self.contribution_source_label.strip(),
            )
        if self.source_assumption:
            object.__setattr__(
                self,
                "source_assumption",
                self.source_assumption.strip(),
            )
        object.__setattr__(self, "diagnostics", dict(self.diagnostics))


@dataclass(frozen=True, slots=True)
class AllocationSchemeResult:
    scheme_id: str
    scheme_name: str
    allocator_type: str
    status: str
    allocations: tuple[ParticipantSchemeAllocation, ...]
    total_allocated: Decimal
    assumptions: tuple[str, ...] = ()
    not_applicable_reason: str = ""
    service_fee_allocations: tuple[ServiceFeeAllocation, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "scheme_id", _require_text(self.scheme_id, "scheme_id"))
        object.__setattr__(
            self,
            "scheme_name",
            _require_text(self.scheme_name, "scheme_name"),
        )
        object.__setattr__(
            self,
            "allocator_type",
            _require_text(self.allocator_type, "allocator_type"),
        )
        if self.status not in {STATUS_APPLICABLE, STATUS_NOT_APPLICABLE}:
            raise ValueError("status must be applicable or not_applicable.")
        object.__setattr__(self, "allocations", tuple(self.allocations))
        object.__setattr__(
            self,
            "total_allocated",
            _to_decimal(self.total_allocated, "total_allocated"),
        )
        object.__setattr__(self, "assumptions", _normalize_assumptions(self.assumptions))
        if self.not_applicable_reason:
            object.__setattr__(
                self,
                "not_applicable_reason",
                self.not_applicable_reason.strip(),
            )
        object.__setattr__(
            self,
            "service_fee_allocations",
            tuple(self.service_fee_allocations),
        )


@dataclass(frozen=True, slots=True)
class AllocationScheme:
    scheme_id: str
    scheme_name: str
    allocator_type: str
    ratios: Mapping[str, Decimal] | None = None
    marginal_contributions: Mapping[str, Decimal] | None = None
    assumptions: tuple[str, ...] | list[str] = ()
    contract_constraints: ContractConstraintSet | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "scheme_id", _require_text(self.scheme_id, "scheme_id"))
        object.__setattr__(
            self,
            "scheme_name",
            _require_text(self.scheme_name, "scheme_name"),
        )
        object.__setattr__(
            self,
            "allocator_type",
            _require_text(self.allocator_type, "allocator_type"),
        )
        if self.ratios is not None:
            object.__setattr__(self, "ratios", dict(self.ratios))
        if self.marginal_contributions is not None:
            object.__setattr__(
                self,
                "marginal_contributions",
                dict(self.marginal_contributions),
            )
        object.__setattr__(
            self,
            "contract_constraints",
            _normalize_contract_constraints(self.contract_constraints),
        )
        object.__setattr__(self, "assumptions", _normalize_assumptions(self.assumptions))


@dataclass(frozen=True, slots=True)
class AllocationSimulationRequest:
    participant_inputs: tuple[ParticipantContributionInput, ...]
    total_amount: Decimal
    schemes: tuple[AllocationScheme, ...]
    assumptions: tuple[str, ...] | list[str] = ()

    def __post_init__(self) -> None:
        participant_inputs = tuple(self.participant_inputs)
        _validated_participant_inputs(participant_inputs)
        object.__setattr__(self, "participant_inputs", participant_inputs)
        object.__setattr__(
            self,
            "total_amount",
            _validated_total_amount(self.total_amount),
        )
        object.__setattr__(self, "schemes", tuple(self.schemes))
        object.__setattr__(self, "assumptions", _normalize_assumptions(self.assumptions))


@dataclass(frozen=True, slots=True)
class AllocationSimulationResult:
    scheme_results: tuple[AllocationSchemeResult, ...]
    assumptions: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "scheme_results", tuple(self.scheme_results))
        object.__setattr__(self, "assumptions", _normalize_assumptions(self.assumptions))


class WeightedContributionAllocator:
    def allocate(
        self,
        participant_inputs: Iterable[ParticipantContributionInput],
        *,
        total_amount: Decimal,
        scheme_id: str = ALLOCATOR_WEIGHTED_CONTRIBUTION,
        scheme_name: str = "Weighted contribution",
        assumptions: tuple[str, ...] | list[str] = (),
        contract_constraints: ContractConstraintSet | None = None,
    ) -> AllocationSchemeResult:
        participants = _validated_participant_inputs(tuple(participant_inputs))
        pool = _validated_total_amount(total_amount)
        constraints = _normalize_contract_constraints(contract_constraints)
        participant_pool, service_fees, failure_reason = _deduct_fixed_service_fees(
            pool,
            constraints,
        )
        if failure_reason:
            return _constraint_failure_result(
                scheme_id=scheme_id,
                scheme_name=scheme_name,
                allocator_type=ALLOCATOR_WEIGHTED_CONTRIBUTION,
                assumptions=assumptions,
                reason=failure_reason,
            )
        contributions = _contributions_from_model_utility(participants)
        return _allocate_by_contributions(
            participants,
            contributions,
            participant_pool,
            scheme_id=scheme_id,
            scheme_name=scheme_name,
            allocator_type=ALLOCATOR_WEIGHTED_CONTRIBUTION,
            assumptions=assumptions,
            not_applicable_reason="total contribution must be positive for weighted allocation.",
            contract_constraints=constraints,
            service_fee_allocations=service_fees,
        )


class ContractRatioAllocator:
    def allocate(
        self,
        participant_inputs: Iterable[ParticipantContributionInput],
        *,
        total_amount: Decimal,
        ratios: Mapping[str, Decimal],
        scheme_id: str = ALLOCATOR_CONTRACT_RATIO,
        scheme_name: str = "Contract ratio",
        assumptions: tuple[str, ...] | list[str] = (),
        contract_constraints: ContractConstraintSet | None = None,
    ) -> AllocationSchemeResult:
        participants = _validated_participant_inputs(tuple(participant_inputs))
        pool = _validated_total_amount(total_amount)
        constraints = _normalize_contract_constraints(contract_constraints)
        participant_pool, service_fees, failure_reason = _deduct_fixed_service_fees(
            pool,
            constraints,
        )
        if failure_reason:
            return _constraint_failure_result(
                scheme_id=scheme_id,
                scheme_name=scheme_name,
                allocator_type=ALLOCATOR_CONTRACT_RATIO,
                assumptions=assumptions,
                reason=failure_reason,
            )
        normalized_ratios = _validated_ratios(ratios, participants)
        allocations = _allocations_from_shares(
            participants,
            normalized_ratios,
            participant_pool,
            raw_contributions=None,
        )
        return _applicable_result_from_allocations(
            scheme_id=scheme_id,
            scheme_name=scheme_name,
            allocator_type=ALLOCATOR_CONTRACT_RATIO,
            allocations=allocations,
            assumptions=assumptions,
            participant_pool=participant_pool,
            contract_constraints=constraints,
            service_fee_allocations=service_fees,
        )


class ShapleySimulationAllocator:
    def allocate(
        self,
        participant_inputs: Iterable[ParticipantContributionInput],
        *,
        total_amount: Decimal,
        marginal_contributions: Mapping[str, Decimal] | None = None,
        scheme_id: str = ALLOCATOR_SHAPLEY,
        scheme_name: str = "Shapley",
        assumptions: tuple[str, ...] | list[str] = (),
        contract_constraints: ContractConstraintSet | None = None,
    ) -> AllocationSchemeResult:
        participants = _validated_participant_inputs(tuple(participant_inputs))
        pool = _validated_total_amount(total_amount)
        if marginal_contributions is None:
            return _not_applicable_result(
                scheme_id=scheme_id,
                scheme_name=scheme_name,
                allocator_type=ALLOCATOR_SHAPLEY,
                total_allocated=Decimal("0"),
                assumptions=assumptions,
                reason="field-level marginal contribution inputs are required for Shapley simulation.",
            )
        constraints = _normalize_contract_constraints(contract_constraints)
        participant_pool, service_fees, failure_reason = _deduct_fixed_service_fees(
            pool,
            constraints,
        )
        if failure_reason:
            return _constraint_failure_result(
                scheme_id=scheme_id,
                scheme_name=scheme_name,
                allocator_type=ALLOCATOR_SHAPLEY,
                assumptions=assumptions,
                reason=failure_reason,
            )
        contributions = _validated_contribution_mapping(
            marginal_contributions,
            participants,
            field_name="marginal contribution",
        )
        return _allocate_by_contributions(
            participants,
            contributions,
            participant_pool,
            scheme_id=scheme_id,
            scheme_name=scheme_name,
            allocator_type=ALLOCATOR_SHAPLEY,
            assumptions=assumptions,
            not_applicable_reason="total marginal contribution must be positive for Shapley simulation.",
            contract_constraints=constraints,
            service_fee_allocations=service_fees,
        )


def run_allocation_simulation(
    request: AllocationSimulationRequest,
) -> AllocationSimulationResult:
    scheme_results: list[AllocationSchemeResult] = []
    for scheme in request.schemes:
        if scheme.allocator_type == ALLOCATOR_WEIGHTED_CONTRIBUTION:
            scheme_results.append(
                WeightedContributionAllocator().allocate(
                    request.participant_inputs,
                    total_amount=request.total_amount,
                    scheme_id=scheme.scheme_id,
                    scheme_name=scheme.scheme_name,
                    assumptions=scheme.assumptions,
                    contract_constraints=scheme.contract_constraints,
                )
            )
        elif scheme.allocator_type == ALLOCATOR_CONTRACT_RATIO:
            if scheme.ratios is None:
                raise ValueError("ratios are required for contract_ratio schemes.")
            scheme_results.append(
                ContractRatioAllocator().allocate(
                    request.participant_inputs,
                    total_amount=request.total_amount,
                    ratios=scheme.ratios,
                    scheme_id=scheme.scheme_id,
                    scheme_name=scheme.scheme_name,
                    assumptions=scheme.assumptions,
                    contract_constraints=scheme.contract_constraints,
                )
            )
        elif scheme.allocator_type == ALLOCATOR_SHAPLEY:
            scheme_results.append(
                ShapleySimulationAllocator().allocate(
                    request.participant_inputs,
                    total_amount=request.total_amount,
                    marginal_contributions=scheme.marginal_contributions,
                    scheme_id=scheme.scheme_id,
                    scheme_name=scheme.scheme_name,
                    assumptions=scheme.assumptions,
                    contract_constraints=scheme.contract_constraints,
                )
            )
        else:
            raise ValueError(f"unsupported allocator_type: {scheme.allocator_type}.")
    return AllocationSimulationResult(
        scheme_results=tuple(scheme_results),
        assumptions=request.assumptions,
    )


def _validated_total_amount(total_amount: Decimal) -> Decimal:
    pool = _to_decimal(total_amount, "total_amount")
    if pool < 0:
        raise ValueError("total_amount must be non-negative.")
    return pool


def _normalize_contract_constraints(
    contract_constraints: ContractConstraintSet | None,
) -> ContractConstraintSet:
    if contract_constraints is None:
        return ContractConstraintSet()
    if not isinstance(contract_constraints, ContractConstraintSet):
        raise ValueError("contract_constraints must be a ContractConstraintSet.")
    return contract_constraints


def _deduct_fixed_service_fees(
    total_amount: Decimal,
    contract_constraints: ContractConstraintSet,
) -> tuple[Decimal, tuple[ServiceFeeAllocation, ...], str]:
    service_fees = tuple(
        ServiceFeeAllocation(
            recipient_id=fixed_fee.recipient_id,
            amount=fixed_fee.amount,
            reason=fixed_fee.reason,
        )
        for fixed_fee in contract_constraints.fixed_service_fees
    )
    fixed_fee_total = sum(fee.amount for fee in service_fees)
    if fixed_fee_total > total_amount:
        return (
            Decimal("0"),
            (),
            "invalid_configuration: fixed service fee total exceeds revenue pool.",
        )
    return total_amount - fixed_fee_total, service_fees, ""


def _validated_participant_inputs(
    participant_inputs: tuple[ParticipantContributionInput, ...],
) -> tuple[ParticipantContributionInput, ...]:
    participant_ids = tuple(
        _require_text(participant_input.participant_id, "participant_id")
        for participant_input in participant_inputs
    )
    if len(set(participant_ids)) != len(participant_ids):
        raise ValueError("participant_id values must be unique.")
    return participant_inputs


def _contributions_from_model_utility(
    participant_inputs: tuple[ParticipantContributionInput, ...],
) -> dict[str, Decimal]:
    contributions: dict[str, Decimal] = {}
    for participant_input in participant_inputs:
        value = (
            Decimal("0")
            if participant_input.model_utility_score is None
            else _to_decimal(
                participant_input.model_utility_score,
                "contribution value",
            )
        )
        if value < 0:
            raise ValueError("contribution value must be non-negative.")
        contributions[participant_input.participant_id] = value
    return contributions


def _validated_contribution_mapping(
    contributions: Mapping[str, Decimal],
    participant_inputs: tuple[ParticipantContributionInput, ...],
    *,
    field_name: str,
) -> dict[str, Decimal]:
    expected = {participant_input.participant_id for participant_input in participant_inputs}
    actual = set(contributions)
    if actual != expected:
        missing = sorted(expected - actual)
        extra = sorted(actual - expected)
        raise ValueError(
            f"{field_name} values must be configured for every participant; "
            f"missing={missing}, extra={extra}."
        )
    normalized: dict[str, Decimal] = {}
    for participant_id, value in contributions.items():
        contribution = _to_decimal(value, field_name)
        if contribution < 0:
            if field_name == "ratio":
                raise ValueError("ratios must be non-negative.")
            raise ValueError(f"{field_name} values must be non-negative.")
        normalized[participant_id] = contribution
    return normalized


def _validated_ratios(
    ratios: Mapping[str, Decimal],
    participant_inputs: tuple[ParticipantContributionInput, ...],
) -> dict[str, Decimal]:
    normalized = _validated_contribution_mapping(
        ratios,
        participant_inputs,
        field_name="ratio",
    )
    if any(ratio < 0 for ratio in normalized.values()):
        raise ValueError("ratios must be non-negative.")
    if sum(normalized.values()) != Decimal("1"):
        raise ValueError("ratios must sum to 1.")
    return normalized


def _allocate_by_contributions(
    participant_inputs: tuple[ParticipantContributionInput, ...],
    contributions: Mapping[str, Decimal],
    total_amount: Decimal,
    *,
    scheme_id: str,
    scheme_name: str,
    allocator_type: str,
    assumptions: tuple[str, ...] | list[str],
    not_applicable_reason: str,
    contract_constraints: ContractConstraintSet,
    service_fee_allocations: tuple[ServiceFeeAllocation, ...],
) -> AllocationSchemeResult:
    contribution_total = sum(contributions.values())
    if contribution_total <= 0:
        return _not_applicable_result(
            scheme_id=scheme_id,
            scheme_name=scheme_name,
            allocator_type=allocator_type,
            total_allocated=Decimal("0"),
            assumptions=assumptions,
            reason=not_applicable_reason,
        )
    shares = {
        participant_id: contribution / contribution_total
        for participant_id, contribution in contributions.items()
    }
    allocations = _allocations_from_shares(
        participant_inputs,
        shares,
        total_amount,
        raw_contributions=contributions,
    )
    return _applicable_result_from_allocations(
        scheme_id=scheme_id,
        scheme_name=scheme_name,
        allocator_type=allocator_type,
        allocations=allocations,
        assumptions=assumptions,
        participant_pool=total_amount,
        contract_constraints=contract_constraints,
        service_fee_allocations=service_fee_allocations,
    )


def _allocations_from_shares(
    participant_inputs: tuple[ParticipantContributionInput, ...],
    shares: Mapping[str, Decimal],
    total_amount: Decimal,
    *,
    raw_contributions: Mapping[str, Decimal] | None,
) -> tuple[ParticipantSchemeAllocation, ...]:
    allocations: list[ParticipantSchemeAllocation] = []
    allocated_so_far = Decimal("0")
    last_index = len(participant_inputs) - 1
    for index, participant_input in enumerate(participant_inputs):
        participant_id = participant_input.participant_id
        share = shares[participant_id]
        if index == last_index:
            allocated_amount = total_amount - allocated_so_far
        else:
            allocated_amount = total_amount * share
            allocated_so_far += allocated_amount
        allocations.append(
            ParticipantSchemeAllocation(
                participant_id=participant_id,
                participant_display_name=participant_input.participant_display_name,
                raw_contribution=(
                    raw_contributions[participant_id]
                    if raw_contributions is not None
                    else None
                ),
                normalized_share=share,
                allocated_amount=allocated_amount,
                contribution_source_type=participant_input.contribution_source_type,
                contribution_source_label=participant_input.contribution_source_label,
                source_assumption=participant_input.source_assumption,
            )
        )
    return tuple(allocations)


def _applicable_result_from_allocations(
    *,
    scheme_id: str,
    scheme_name: str,
    allocator_type: str,
    allocations: tuple[ParticipantSchemeAllocation, ...],
    assumptions: tuple[str, ...] | list[str],
    participant_pool: Decimal,
    contract_constraints: ContractConstraintSet,
    service_fee_allocations: tuple[ServiceFeeAllocation, ...],
) -> AllocationSchemeResult:
    adjusted_allocations, failure_reason = _apply_participant_constraints(
        allocations,
        participant_pool,
        contract_constraints,
    )
    if failure_reason:
        return _constraint_failure_result(
            scheme_id=scheme_id,
            scheme_name=scheme_name,
            allocator_type=allocator_type,
            assumptions=assumptions,
            reason=failure_reason,
        )
    return AllocationSchemeResult(
        scheme_id=scheme_id,
        scheme_name=scheme_name,
        allocator_type=allocator_type,
        status=STATUS_APPLICABLE,
        allocations=adjusted_allocations,
        total_allocated=(
            sum(allocation.allocated_amount for allocation in adjusted_allocations)
            + sum(fee.amount for fee in service_fee_allocations)
        ),
        assumptions=assumptions,
        service_fee_allocations=service_fee_allocations,
    )


def _apply_participant_constraints(
    allocations: tuple[ParticipantSchemeAllocation, ...],
    participant_pool: Decimal,
    contract_constraints: ContractConstraintSet,
) -> tuple[tuple[ParticipantSchemeAllocation, ...], str]:
    if not allocations:
        return allocations, ""
    participant_ids = {allocation.participant_id for allocation in allocations}
    floors, caps, reason = _validated_floor_cap_maps(
        contract_constraints,
        participant_ids,
    )
    if reason:
        return (), reason
    manual_adjustments, reason = _validated_manual_adjustment_map(
        contract_constraints,
        participant_ids,
    )
    if reason:
        return (), reason
    if not floors and not caps and not manual_adjustments:
        return allocations, ""

    amounts = {
        allocation.participant_id: allocation.allocated_amount
        for allocation in allocations
    }
    base_weights = dict(amounts)
    diagnostics_by_participant: dict[str, dict[str, Any]] = {
        allocation.participant_id: {}
        for allocation in allocations
    }

    amounts, reason = _redistribute_with_floor_cap(
        amounts,
        base_weights,
        floors,
        caps,
        participant_pool,
    )
    if reason:
        return (), reason

    amounts, reason = _apply_manual_adjustments_to_amounts(
        amounts,
        manual_adjustments,
        floors,
        caps,
        diagnostics_by_participant,
    )
    if reason:
        return (), reason

    if sum(amounts.values()) != participant_pool:
        return (), "invalid_configuration: contract constraints do not conserve pool."

    return (
        _rebuild_allocations(
            allocations,
            amounts,
            participant_pool,
            diagnostics_by_participant,
        ),
        "",
    )


def _validated_floor_cap_maps(
    contract_constraints: ContractConstraintSet,
    participant_ids: set[str],
) -> tuple[dict[str, Decimal], dict[str, Decimal], str]:
    floors: dict[str, Decimal] = {}
    caps: dict[str, Decimal] = {}
    for floor in contract_constraints.floors:
        if floor.participant_id not in participant_ids:
            return {}, {}, "invalid_configuration: floor participant is unknown."
        floors[floor.participant_id] = floor.minimum_amount
    for cap in contract_constraints.caps:
        if cap.participant_id not in participant_ids:
            return {}, {}, "invalid_configuration: cap participant is unknown."
        caps[cap.participant_id] = cap.maximum_amount
    for participant_id, minimum_amount in floors.items():
        maximum_amount = caps.get(participant_id)
        if maximum_amount is not None and minimum_amount > maximum_amount:
            return {}, {}, "invalid_configuration: floor exceeds cap."
    return floors, caps, ""


def _validated_manual_adjustment_map(
    contract_constraints: ContractConstraintSet,
    participant_ids: set[str],
) -> tuple[dict[str, list[ManualAdjustment]], str]:
    adjustments_by_participant: dict[str, list[ManualAdjustment]] = {}
    for adjustment in contract_constraints.manual_adjustments:
        if adjustment.participant_id not in participant_ids:
            return {}, "invalid_manual_adjustment: participant is unknown."
        adjustments_by_participant.setdefault(adjustment.participant_id, []).append(
            adjustment
        )
    return adjustments_by_participant, ""


def _redistribute_with_floor_cap(
    amounts: dict[str, Decimal],
    base_weights: dict[str, Decimal],
    floors: Mapping[str, Decimal],
    caps: Mapping[str, Decimal],
    participant_pool: Decimal,
) -> tuple[dict[str, Decimal], str]:
    if sum(floors.values()) > participant_pool:
        return {}, "invalid_configuration: floor total exceeds participant pool."
    if set(caps) == set(amounts) and sum(caps.values()) < participant_pool:
        return {}, "invalid_configuration: cap total is below participant pool."

    adjusted = dict(amounts)

    for _ in range(len(adjusted) + 1):
        surplus = Decimal("0")
        for participant_id, cap in caps.items():
            if adjusted[participant_id] > cap:
                surplus += adjusted[participant_id] - cap
                adjusted[participant_id] = cap

        if surplus == 0:
            break

        eligible = [
            participant_id
            for participant_id in adjusted
            if participant_id not in caps or adjusted[participant_id] < caps[participant_id]
        ]
        if not eligible:
            return {}, "invalid_configuration: cap constraints cannot conserve pool."
        weight_total = sum(base_weights[participant_id] for participant_id in eligible)
        if weight_total <= 0:
            return (
                {},
                "invalid_configuration: redistribution requires positive base allocation.",
            )
        allocated_so_far = Decimal("0")
        last_participant_id = eligible[-1]
        for participant_id in eligible:
            if participant_id == last_participant_id:
                adjusted[participant_id] += surplus - allocated_so_far
            else:
                redistributed = surplus * (
                    base_weights[participant_id] / weight_total
                )
                adjusted[participant_id] += redistributed
                allocated_so_far += redistributed
    else:
        return {}, "invalid_configuration: cap redistribution did not converge."

    for _ in range(len(adjusted) + 1):
        deficit = Decimal("0")
        floor_adjusted_participants: set[str] = set()
        for participant_id, floor in floors.items():
            if adjusted[participant_id] < floor:
                deficit += floor - adjusted[participant_id]
                adjusted[participant_id] = floor
                floor_adjusted_participants.add(participant_id)

        if deficit == 0:
            break

        donors = [
            participant_id
            for participant_id, amount in adjusted.items()
            if participant_id not in floor_adjusted_participants
            and amount > floors.get(participant_id, Decimal("0"))
        ]
        available = sum(
            adjusted[participant_id] - floors.get(participant_id, Decimal("0"))
            for participant_id in donors
        )
        if available < deficit:
            return {}, "invalid_configuration: floor constraints cannot conserve pool."
        if available <= 0:
            return (
                {},
                "invalid_configuration: floor constraints have no funding source.",
            )
        reduced_so_far = Decimal("0")
        last_participant_id = donors[-1]
        for participant_id in donors:
            if participant_id == last_participant_id:
                reduction = deficit - reduced_so_far
            else:
                available_for_participant = adjusted[participant_id] - floors.get(
                    participant_id,
                    Decimal("0"),
                )
                reduction = deficit * (available_for_participant / available)
                reduced_so_far += reduction
            adjusted[participant_id] -= reduction
    else:
        return {}, "invalid_configuration: floor redistribution did not converge."

    reason = _validate_floor_cap_amounts(adjusted, floors, caps)
    if reason:
        return {}, reason
    if sum(adjusted.values()) != participant_pool:
        return {}, "invalid_configuration: floor/cap constraints do not conserve pool."
    return adjusted, ""


def _validate_floor_cap_amounts(
    amounts: Mapping[str, Decimal],
    floors: Mapping[str, Decimal],
    caps: Mapping[str, Decimal],
) -> str:
    for participant_id, amount in amounts.items():
        if amount < 0:
            return "invalid_configuration: participant allocation became negative."
        floor = floors.get(participant_id)
        if floor is not None and amount < floor:
            return "invalid_configuration: floor constraint is not satisfied."
        cap = caps.get(participant_id)
        if cap is not None and amount > cap:
            return "invalid_configuration: cap constraint is not satisfied."
    return ""


def _apply_manual_adjustments_to_amounts(
    amounts: dict[str, Decimal],
    manual_adjustments: Mapping[str, list[ManualAdjustment]],
    floors: Mapping[str, Decimal],
    caps: Mapping[str, Decimal],
    diagnostics_by_participant: dict[str, dict[str, Any]],
) -> tuple[dict[str, Decimal], str]:
    if not manual_adjustments:
        return amounts, ""
    delta_by_participant = {
        participant_id: sum(adjustment.amount_delta for adjustment in adjustments)
        for participant_id, adjustments in manual_adjustments.items()
    }
    if sum(delta_by_participant.values()) != Decimal("0"):
        return {}, "invalid_manual_adjustment: manual adjustments must sum to zero."

    adjusted = dict(amounts)
    for participant_id, amount_delta in delta_by_participant.items():
        adjusted[participant_id] = adjusted[participant_id] + amount_delta
        if adjusted[participant_id] < 0:
            return {}, "invalid_manual_adjustment: participant allocation became negative."
        adjustments = manual_adjustments[participant_id]
        diagnostics_by_participant[participant_id].update(
            {
                "manual_adjustment_delta": amount_delta,
                "manual_adjustment_reason": " | ".join(
                    adjustment.reason for adjustment in adjustments
                ),
                "manual_adjustment_approver": " | ".join(
                    adjustment.approver for adjustment in adjustments
                ),
            }
        )

    reason = _validate_floor_cap_amounts(adjusted, floors, caps)
    if reason:
        return {}, reason.replace("invalid_configuration", "invalid_manual_adjustment")
    return adjusted, ""


def _rebuild_allocations(
    allocations: tuple[ParticipantSchemeAllocation, ...],
    amounts: Mapping[str, Decimal],
    participant_pool: Decimal,
    diagnostics_by_participant: Mapping[str, Mapping[str, Any]],
) -> tuple[ParticipantSchemeAllocation, ...]:
    rebuilt: list[ParticipantSchemeAllocation] = []
    for allocation in allocations:
        participant_id = allocation.participant_id
        allocated_amount = amounts[participant_id]
        normalized_share = (
            Decimal("0") if participant_pool == 0 else allocated_amount / participant_pool
        )
        rebuilt.append(
            ParticipantSchemeAllocation(
                participant_id=participant_id,
                participant_display_name=allocation.participant_display_name,
                raw_contribution=allocation.raw_contribution,
                normalized_share=normalized_share,
                allocated_amount=allocated_amount,
                contribution_source_type=allocation.contribution_source_type,
                contribution_source_label=allocation.contribution_source_label,
                source_assumption=allocation.source_assumption,
                diagnostics={
                    **dict(allocation.diagnostics),
                    **dict(diagnostics_by_participant.get(participant_id, {})),
                },
            )
        )
    return tuple(rebuilt)


def _constraint_failure_result(
    *,
    scheme_id: str,
    scheme_name: str,
    allocator_type: str,
    assumptions: tuple[str, ...] | list[str],
    reason: str,
) -> AllocationSchemeResult:
    return _not_applicable_result(
        scheme_id=scheme_id,
        scheme_name=scheme_name,
        allocator_type=allocator_type,
        total_allocated=Decimal("0"),
        assumptions=assumptions,
        reason=reason,
    )


def _not_applicable_result(
    *,
    scheme_id: str,
    scheme_name: str,
    allocator_type: str,
    total_allocated: Decimal,
    assumptions: tuple[str, ...] | list[str],
    reason: str,
) -> AllocationSchemeResult:
    return AllocationSchemeResult(
        scheme_id=scheme_id,
        scheme_name=scheme_name,
        allocator_type=allocator_type,
        status=STATUS_NOT_APPLICABLE,
        allocations=(),
        total_allocated=total_allocated,
        assumptions=assumptions,
        not_applicable_reason=reason,
    )
