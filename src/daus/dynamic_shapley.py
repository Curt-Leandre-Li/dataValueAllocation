from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from decimal import Decimal
from itertools import combinations
from math import factorial
from typing import Any

from .schemas import (
    AuditRecord,
    normalize_assumptions,
    normalize_source_type,
    require_non_negative_decimal,
    require_text,
    to_decimal,
)


ALGORITHM_STRATEGY_LEGACY = "legacy"
ALGORITHM_STRATEGY_MD_DSHAP = "md_dshap"
DYNAMIC_SHAPLEY_STATUS_APPLICABLE = "applicable"
DYNAMIC_SHAPLEY_STATUS_NOT_APPLICABLE = "not_applicable"
DEFAULT_EXACT_LOCAL_SUPPORT_LIMIT = 8


def normalize_algorithm_strategy(algorithm_strategy: str) -> str:
    normalized = require_text(algorithm_strategy, "algorithm_strategy")
    if normalized not in {ALGORITHM_STRATEGY_LEGACY, ALGORITHM_STRATEGY_MD_DSHAP}:
        raise ValueError("algorithm_strategy must be legacy or md_dshap.")
    return normalized


@dataclass(frozen=True, slots=True)
class DynamicShapleyTask:
    task_id: str
    participant_ids: tuple[str, ...] | list[str]
    utility_by_coalition: Mapping[tuple[str, ...] | frozenset[str], Decimal]
    task_label: str = ""
    task_weight: Decimal = Decimal("1")
    max_exact_support_size: int = DEFAULT_EXACT_LOCAL_SUPPORT_LIMIT
    source_type: str = "simulation"
    evidence: str = "dynamic Shapley task utility evidence"
    assumptions: tuple[str, ...] | list[str] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        object.__setattr__(self, "task_id", require_text(self.task_id, "task_id"))
        if self.task_label:
            object.__setattr__(self, "task_label", self.task_label.strip())
        participant_ids = tuple(
            require_text(participant_id, "participant_id")
            for participant_id in self.participant_ids
        )
        if len(set(participant_ids)) != len(participant_ids):
            raise ValueError("task participant_ids must be unique.")
        if not participant_ids:
            raise ValueError("task participant_ids must include at least one item.")
        object.__setattr__(self, "participant_ids", participant_ids)
        max_exact_support_size = _require_support_limit(
            self.max_exact_support_size,
            "max_exact_support_size",
        )
        object.__setattr__(
            self,
            "max_exact_support_size",
            max_exact_support_size,
        )
        if len(participant_ids) > max_exact_support_size:
            raise ValueError(
                "exact-local dynamic Shapley support size "
                f"{len(participant_ids)} exceeds safety limit "
                f"{max_exact_support_size}."
            )
        object.__setattr__(
            self,
            "task_weight",
            require_non_negative_decimal(self.task_weight, "task_weight"),
        )
        object.__setattr__(self, "source_type", normalize_source_type(self.source_type))
        object.__setattr__(self, "evidence", require_text(self.evidence, "evidence"))
        object.__setattr__(
            self,
            "assumptions",
            normalize_assumptions(self.assumptions),
        )
        object.__setattr__(
            self,
            "utility_by_coalition",
            _normalize_utility_map(self.utility_by_coalition, participant_ids),
        )

    @property
    def cache_signature(self) -> tuple[tuple[str, ...], tuple[tuple[tuple[str, ...], str], ...]]:
        return (
            self.participant_ids,
            tuple(
                sorted(
                    (coalition, str(value))
                    for coalition, value in self.utility_by_coalition.items()
                )
            ),
        )

    def utility(self, participant_ids: tuple[str, ...] | frozenset[str]) -> Decimal:
        key = _coalition_key(participant_ids)
        if key not in self.utility_by_coalition:
            raise ValueError(
                f"utility value is missing for task {self.task_id} coalition {key}."
            )
        return self.utility_by_coalition[key]


@dataclass(slots=True)
class DynamicShapleyCache:
    utility_values: dict[tuple[str, tuple[str, ...]], Decimal] = field(
        default_factory=dict
    )
    task_columns: dict[
        tuple[str, tuple[str, ...], tuple[tuple[tuple[str, ...], str], ...]],
        dict[str, Decimal],
    ] = field(default_factory=dict)
    utility_cache_hits: int = 0
    utility_cache_misses: int = 0
    column_cache_hits: int = 0
    column_cache_misses: int = 0

    def get_utility(
        self,
        task: DynamicShapleyTask,
        participant_ids: tuple[str, ...] | frozenset[str],
    ) -> Decimal | None:
        key = (task.task_id, _coalition_key(participant_ids))
        if key in self.utility_values:
            self.utility_cache_hits += 1
            return self.utility_values[key]
        self.utility_cache_misses += 1
        return None

    def put_utility(
        self,
        task: DynamicShapleyTask,
        participant_ids: tuple[str, ...] | frozenset[str],
        value: Decimal,
    ) -> None:
        self.utility_values[(task.task_id, _coalition_key(participant_ids))] = value

    def get_task_column(self, task: DynamicShapleyTask) -> dict[str, Decimal] | None:
        key = _task_column_cache_key(task)
        if key in self.task_columns:
            self.column_cache_hits += 1
            return dict(self.task_columns[key])
        self.column_cache_misses += 1
        return None

    def put_task_column(
        self,
        task: DynamicShapleyTask,
        contributions: Mapping[str, Decimal],
    ) -> None:
        self.task_columns[_task_column_cache_key(task)] = dict(contributions)


@dataclass(frozen=True, slots=True)
class ShapleyContributionMatrix:
    participant_ids: tuple[str, ...]
    task_ids: tuple[str, ...]
    values: Mapping[str, Mapping[str, Decimal]]
    task_weights: Mapping[str, Decimal]

    def __post_init__(self) -> None:
        participant_ids = tuple(
            require_text(participant_id, "participant_id")
            for participant_id in self.participant_ids
        )
        task_ids = tuple(require_text(task_id, "task_id") for task_id in self.task_ids)
        object.__setattr__(self, "participant_ids", participant_ids)
        object.__setattr__(self, "task_ids", task_ids)
        object.__setattr__(
            self,
            "task_weights",
            {
                require_text(task_id, "task_id"): require_non_negative_decimal(
                    weight,
                    "task_weight",
                )
                for task_id, weight in dict(self.task_weights).items()
            },
        )
        object.__setattr__(
            self,
            "values",
            {
                participant_id: {
                    task_id: to_decimal(
                        dict(dict(self.values).get(participant_id, {})).get(
                            task_id,
                            Decimal("0"),
                        ),
                        "matrix contribution",
                    )
                    for task_id in task_ids
                }
                for participant_id in participant_ids
            },
        )

    def contribution(self, participant_id: str, task_id: str) -> Decimal:
        return self.values[participant_id][task_id]

    def task_column(self, task_id: str) -> dict[str, Decimal]:
        return {
            participant_id: self.values[participant_id][task_id]
            for participant_id in self.participant_ids
        }

    def aggregate_contributions(self) -> dict[str, Decimal]:
        return {
            participant_id: sum(
                self.values[participant_id][task_id] * self.task_weights[task_id]
                for task_id in self.task_ids
            )
            for participant_id in self.participant_ids
        }

    def public_dict(self) -> dict[str, Any]:
        return {
            "participant_ids": list(self.participant_ids),
            "task_ids": list(self.task_ids),
            "task_weights": {
                task_id: str(self.task_weights[task_id])
                for task_id in self.task_ids
            },
            "values": {
                participant_id: {
                    task_id: str(value)
                    for task_id, value in task_values.items()
                }
                for participant_id, task_values in self.values.items()
            },
        }


@dataclass(frozen=True, slots=True)
class DynamicShapleyResult:
    status: str
    algorithm_strategy: str
    matrix: ShapleyContributionMatrix | None = None
    aggregated_contributions: Mapping[str, Decimal] = field(default_factory=dict)
    updated_task_ids: tuple[str, ...] = ()
    unchanged_task_ids: tuple[str, ...] = ()
    cache_hits: int = 0
    cache_misses: int = 0
    assumptions: tuple[str, ...] = ()
    audit_records: tuple[AuditRecord, ...] = ()
    not_applicable_reason: str = ""

    def __post_init__(self) -> None:
        if self.status not in {
            DYNAMIC_SHAPLEY_STATUS_APPLICABLE,
            DYNAMIC_SHAPLEY_STATUS_NOT_APPLICABLE,
        }:
            raise ValueError("dynamic Shapley status must be applicable or not_applicable.")
        object.__setattr__(
            self,
            "algorithm_strategy",
            normalize_algorithm_strategy(self.algorithm_strategy),
        )
        object.__setattr__(
            self,
            "aggregated_contributions",
            {
                require_text(participant_id, "participant_id"): require_non_negative_decimal(
                    value,
                    "aggregated_contribution",
                )
                for participant_id, value in dict(self.aggregated_contributions).items()
            },
        )
        object.__setattr__(
            self,
            "updated_task_ids",
            tuple(require_text(task_id, "task_id") for task_id in self.updated_task_ids),
        )
        object.__setattr__(
            self,
            "unchanged_task_ids",
            tuple(
                require_text(task_id, "task_id")
                for task_id in self.unchanged_task_ids
            ),
        )
        object.__setattr__(self, "assumptions", normalize_assumptions(self.assumptions))
        object.__setattr__(self, "audit_records", tuple(self.audit_records))
        if self.not_applicable_reason:
            object.__setattr__(
                self,
                "not_applicable_reason",
                self.not_applicable_reason.strip(),
            )

    def public_dict(self) -> dict[str, Any]:
        return {
            "status": self.status,
            "algorithm_strategy": self.algorithm_strategy,
            "matrix": None if self.matrix is None else self.matrix.public_dict(),
            "aggregated_contributions": {
                participant_id: str(value)
                for participant_id, value in self.aggregated_contributions.items()
            },
            "updated_task_ids": list(self.updated_task_ids),
            "unchanged_task_ids": list(self.unchanged_task_ids),
            "cache_hits": self.cache_hits,
            "cache_misses": self.cache_misses,
            "assumptions": list(self.assumptions),
            "not_applicable_reason": self.not_applicable_reason,
        }


def calculate_dynamic_shapley_matrix(
    tasks: tuple[DynamicShapleyTask, ...] | list[DynamicShapleyTask],
    *,
    participant_ids: tuple[str, ...] | list[str] | None = None,
    cache: DynamicShapleyCache | None = None,
    algorithm_strategy: str = ALGORITHM_STRATEGY_MD_DSHAP,
) -> DynamicShapleyResult:
    strategy = normalize_algorithm_strategy(algorithm_strategy)
    if strategy == ALGORITHM_STRATEGY_LEGACY:
        return _not_applicable_result(
            strategy,
            "legacy strategy selected; dynamic Shapley matrix was not computed.",
        )

    normalized_tasks = tuple(tasks)
    if not normalized_tasks:
        return _not_applicable_result(
            strategy,
            "MD-DShap requires at least one task with field-level utility values.",
        )
    support_limit_reason = _support_limit_reason(normalized_tasks)
    if support_limit_reason:
        return _not_applicable_result(strategy, support_limit_reason)

    participant_key = _participant_key(participant_ids, normalized_tasks)
    working_cache = cache or DynamicShapleyCache()
    matrix_values: dict[str, dict[str, Decimal]] = {
        participant_id: {}
        for participant_id in participant_key
    }
    updated_task_ids: list[str] = []
    unchanged_task_ids: list[str] = []
    task_weights: dict[str, Decimal] = {}

    for task in normalized_tasks:
        cached_column = working_cache.get_task_column(task)
        if cached_column is None:
            local_column = _compute_task_column(task, working_cache)
            working_cache.put_task_column(task, local_column)
            updated_task_ids.append(task.task_id)
        else:
            local_column = cached_column
            unchanged_task_ids.append(task.task_id)
        task_weights[task.task_id] = task.task_weight
        for participant_id in participant_key:
            matrix_values[participant_id][task.task_id] = local_column.get(
                participant_id,
                Decimal("0"),
            )

    matrix = ShapleyContributionMatrix(
        participant_ids=participant_key,
        task_ids=tuple(task.task_id for task in normalized_tasks),
        values=matrix_values,
        task_weights=task_weights,
    )
    assumptions = (
        "MD-DShap maintains participant-by-task Shapley values as a reusable matrix.",
        "Exact local Shapley is computed only for each task's declared participant support.",
        "Exact local Shapley is capped by per-task support size to avoid unbounded coalition enumeration.",
        "Task weights aggregate matrix columns into allocation-ready marginal contributions.",
    )
    audit_record = AuditRecord(
        event_type="calculation_run",
        source_type="simulation",
        config={
            "algorithm_strategy": strategy,
            "task_count": str(len(normalized_tasks)),
        },
        assumptions=assumptions,
        message=(
            "Dynamic Shapley matrix calculated with localized task columns; "
            f"updated={len(updated_task_ids)}, reused={len(unchanged_task_ids)}."
        ),
    )
    return DynamicShapleyResult(
        status=DYNAMIC_SHAPLEY_STATUS_APPLICABLE,
        algorithm_strategy=strategy,
        matrix=matrix,
        aggregated_contributions=matrix.aggregate_contributions(),
        updated_task_ids=tuple(updated_task_ids),
        unchanged_task_ids=tuple(unchanged_task_ids),
        cache_hits=working_cache.utility_cache_hits + working_cache.column_cache_hits,
        cache_misses=working_cache.utility_cache_misses + working_cache.column_cache_misses,
        assumptions=assumptions,
        audit_records=(audit_record,),
    )


def _compute_task_column(
    task: DynamicShapleyTask,
    cache: DynamicShapleyCache,
) -> dict[str, Decimal]:
    participant_ids = task.participant_ids
    participant_count = len(participant_ids)
    if participant_count > task.max_exact_support_size:
        raise ValueError(
            "exact-local dynamic Shapley support size "
            f"{participant_count} exceeds safety limit "
            f"{task.max_exact_support_size}."
        )
    denominator = Decimal(factorial(participant_count))
    contributions = {participant_id: Decimal("0") for participant_id in participant_ids}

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
                marginal = _cached_utility(
                    task,
                    coalition_with_participant,
                    cache,
                ) - _cached_utility(task, coalition, cache)
                contributions[participant_id] += weight * marginal
    return contributions


def _cached_utility(
    task: DynamicShapleyTask,
    participant_ids: tuple[str, ...] | frozenset[str],
    cache: DynamicShapleyCache,
) -> Decimal:
    cached_value = cache.get_utility(task, participant_ids)
    if cached_value is not None:
        return cached_value
    value = task.utility(participant_ids)
    cache.put_utility(task, participant_ids, value)
    return value


def _not_applicable_result(
    algorithm_strategy: str,
    reason: str,
) -> DynamicShapleyResult:
    assumptions = (
        "Dynamic Shapley did not fabricate contribution values without explicit task utilities.",
    )
    audit_record = AuditRecord(
        event_type="calculation_run",
        source_type="simulation",
        config={"algorithm_strategy": algorithm_strategy},
        assumptions=assumptions,
        message=reason,
    )
    return DynamicShapleyResult(
        status=DYNAMIC_SHAPLEY_STATUS_NOT_APPLICABLE,
        algorithm_strategy=algorithm_strategy,
        assumptions=assumptions,
        audit_records=(audit_record,),
        not_applicable_reason=reason,
    )


def _normalize_utility_map(
    utility_by_coalition: Mapping[tuple[str, ...] | frozenset[str], Decimal],
    participant_ids: tuple[str, ...],
) -> dict[tuple[str, ...], Decimal]:
    participant_set = set(participant_ids)
    normalized: dict[tuple[str, ...], Decimal] = {}
    for coalition, value in dict(utility_by_coalition).items():
        key = _coalition_key(coalition)
        if not set(key).issubset(participant_set):
            raise ValueError("utility coalition contains unknown participant_id.")
        normalized[key] = to_decimal(value, "utility value")
    required_keys = {
        _coalition_key(subset)
        for size in range(len(participant_ids) + 1)
        for subset in combinations(participant_ids, size)
    }
    missing = sorted(required_keys - set(normalized))
    if missing:
        raise ValueError(f"utility values are missing for coalitions: {missing}.")
    return normalized


def _require_support_limit(value: int, field_name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{field_name} must be a positive integer.")
    if value <= 0:
        raise ValueError(f"{field_name} must be a positive integer.")
    return value


def _support_limit_reason(tasks: tuple[DynamicShapleyTask, ...]) -> str:
    for task in tasks:
        if len(task.participant_ids) > task.max_exact_support_size:
            return (
                "MD-DShap exact-local support size for task "
                f"{task.task_id} exceeds safety limit "
                f"{task.max_exact_support_size}."
            )
    return ""


def _participant_key(
    participant_ids: tuple[str, ...] | list[str] | None,
    tasks: tuple[DynamicShapleyTask, ...],
) -> tuple[str, ...]:
    if participant_ids is not None:
        key = tuple(
            require_text(participant_id, "participant_id")
            for participant_id in participant_ids
        )
    else:
        seen: list[str] = []
        for task in tasks:
            for participant_id in task.participant_ids:
                if participant_id not in seen:
                    seen.append(participant_id)
        key = tuple(seen)
    if len(set(key)) != len(key):
        raise ValueError("participant_ids must be unique.")
    task_participants = {
        participant_id
        for task in tasks
        for participant_id in task.participant_ids
    }
    if not task_participants.issubset(set(key)):
        raise ValueError("participant_ids must include every task participant.")
    return key


def _coalition_key(coalition: tuple[str, ...] | frozenset[str]) -> tuple[str, ...]:
    if isinstance(coalition, str):
        raise ValueError("coalition must be an iterable of participant ids.")
    return tuple(sorted(require_text(item, "participant_id") for item in coalition))


def _task_column_cache_key(
    task: DynamicShapleyTask,
) -> tuple[str, tuple[str, ...], tuple[tuple[tuple[str, ...], str], ...]]:
    participant_ids, utility_signature = task.cache_signature
    return (task.task_id, participant_ids, utility_signature)
