from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from typing import Any

from allocation.contribution_inputs import ParticipantContributionInput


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
class ParticipantSchemeAllocation:
    participant_id: str
    participant_display_name: str
    raw_contribution: Decimal | None
    normalized_share: Decimal
    allocated_amount: Decimal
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


@dataclass(frozen=True, slots=True)
class AllocationScheme:
    scheme_id: str
    scheme_name: str
    allocator_type: str
    ratios: Mapping[str, Decimal] | None = None
    marginal_contributions: Mapping[str, Decimal] | None = None
    assumptions: tuple[str, ...] | list[str] = ()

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
    ) -> AllocationSchemeResult:
        participants = _validated_participant_inputs(tuple(participant_inputs))
        pool = _validated_total_amount(total_amount)
        contributions = _contributions_from_model_utility(participants)
        return _allocate_by_contributions(
            participants,
            contributions,
            pool,
            scheme_id=scheme_id,
            scheme_name=scheme_name,
            allocator_type=ALLOCATOR_WEIGHTED_CONTRIBUTION,
            assumptions=assumptions,
            not_applicable_reason="total contribution must be positive for weighted allocation.",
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
    ) -> AllocationSchemeResult:
        participants = _validated_participant_inputs(tuple(participant_inputs))
        pool = _validated_total_amount(total_amount)
        normalized_ratios = _validated_ratios(ratios, participants)
        allocations = _allocations_from_shares(
            participants,
            normalized_ratios,
            pool,
            raw_contributions=None,
        )
        return AllocationSchemeResult(
            scheme_id=scheme_id,
            scheme_name=scheme_name,
            allocator_type=ALLOCATOR_CONTRACT_RATIO,
            status=STATUS_APPLICABLE,
            allocations=allocations,
            total_allocated=sum(allocation.allocated_amount for allocation in allocations),
            assumptions=assumptions,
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
        contributions = _validated_contribution_mapping(
            marginal_contributions,
            participants,
            field_name="marginal contribution",
        )
        return _allocate_by_contributions(
            participants,
            contributions,
            pool,
            scheme_id=scheme_id,
            scheme_name=scheme_name,
            allocator_type=ALLOCATOR_SHAPLEY,
            assumptions=assumptions,
            not_applicable_reason="total marginal contribution must be positive for Shapley simulation.",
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
    return AllocationSchemeResult(
        scheme_id=scheme_id,
        scheme_name=scheme_name,
        allocator_type=allocator_type,
        status=STATUS_APPLICABLE,
        allocations=allocations,
        total_allocated=sum(allocation.allocated_amount for allocation in allocations),
        assumptions=assumptions,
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
            )
        )
    return tuple(allocations)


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
