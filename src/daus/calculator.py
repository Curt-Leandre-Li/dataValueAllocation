from __future__ import annotations

from decimal import Decimal
from typing import Iterable

from .audit import input_audit_record, result_audit_record
from .schemas import (
    DAUS_ALGORITHM_STRATEGY_MD_DSHAP,
    DAUS_MODE_ADJUSTED_UTILITY,
    DAUS_MODE_DYNAMIC_SHAPLEY,
    DAUS_MODE_SHAPLEY,
    DAUS_SHAPLEY_AUTO,
    DAUS_SHAPLEY_REQUIRED,
    DAUS_STATUS_APPLICABLE,
    DAUS_STATUS_NOT_APPLICABLE,
    AuditRecord,
    ContributionSignal,
    ContributionSubject,
    DAUSContributionInput,
    DAUSResult,
    DAUSUtilityConfig,
    UtilityComputationInput,
    UtilityComputationResult,
)
from .dynamic_shapley import (
    DYNAMIC_SHAPLEY_STATUS_APPLICABLE,
    DynamicShapleyCache,
    DynamicShapleyTask,
    calculate_dynamic_shapley_matrix,
)
from .utility import (
    apply_scores_to_vectors,
    build_participant_vector,
    calculate_shapley_scores,
)


def calculate_daus(
    contribution_inputs: Iterable[DAUSContributionInput | UtilityComputationInput],
    config: DAUSUtilityConfig | None = None,
    *,
    dynamic_shapley_tasks: Iterable[DynamicShapleyTask] = (),
    dynamic_shapley_cache: DynamicShapleyCache | None = None,
) -> UtilityComputationResult:
    effective_config = config or DAUSUtilityConfig()
    inputs = tuple(_normalize_computation_input(item) for item in contribution_inputs)
    if not inputs:
        assumptions = (
            *effective_config.assumptions,
            "No contribution signals were supplied.",
        )
        audit_record = AuditRecord(
            event_type="result_finalized",
            source_type="simulation",
            config=effective_config.public_dict(),
            assumptions=assumptions,
            message=(
                "DAUS returned not_applicable because no contribution signals "
                "were supplied."
            ),
        )
        return DAUSResult(
            status=DAUS_STATUS_NOT_APPLICABLE,
            participant_vectors=(),
            total_daus_score=Decimal("0"),
            contribution_shares={},
            used_shapley=False,
            calculation_mode=DAUS_MODE_ADJUSTED_UTILITY,
            source_types=(),
            assumptions=assumptions,
            audit_records=(audit_record,),
            algorithm_strategy=effective_config.algorithm_strategy,
            not_applicable_reason="no DAUS contribution inputs supplied",
        )

    _reject_duplicate_participants(inputs)
    input_audits = tuple(
        input_audit_record(contribution_input, effective_config)
        for contribution_input in inputs
    )
    vectors = tuple(
        build_participant_vector(contribution_input, effective_config)
        for contribution_input in inputs
    )

    has_model_contribution_data = all(
        contribution_input.model_contribution_score is not None
        for contribution_input in inputs
    )
    uses_dynamic_strategy = (
        effective_config.algorithm_strategy == DAUS_ALGORITHM_STRATEGY_MD_DSHAP
    )
    if (
        effective_config.shapley_mode == DAUS_SHAPLEY_REQUIRED
        and not has_model_contribution_data
        and not uses_dynamic_strategy
    ):
        assumptions = (
            *effective_config.assumptions,
            "Shapley was required but field/model contribution signals were missing.",
        )
        result = DAUSResult(
            status=DAUS_STATUS_NOT_APPLICABLE,
            participant_vectors=apply_scores_to_vectors(vectors, _zero_scores(vectors)),
            total_daus_score=Decimal("0"),
            contribution_shares=_zero_scores(vectors),
            used_shapley=False,
            calculation_mode=DAUS_MODE_SHAPLEY,
            source_types=_source_types(vectors),
            assumptions=assumptions,
            audit_records=input_audits,
            algorithm_strategy=effective_config.algorithm_strategy,
            not_applicable_reason=(
                "field/model contribution evidence is required for DAUS Shapley mode"
            ),
        )
        return _with_result_audit(result, effective_config)

    dynamic_result = None
    if (
        uses_dynamic_strategy
        and effective_config.shapley_mode in {DAUS_SHAPLEY_AUTO, DAUS_SHAPLEY_REQUIRED}
    ):
        task_inputs = tuple(dynamic_shapley_tasks)
        dynamic_result = calculate_dynamic_shapley_matrix(
            task_inputs,
            participant_ids=tuple(vector.participant_id for vector in vectors),
            cache=dynamic_shapley_cache,
            algorithm_strategy=DAUS_ALGORITHM_STRATEGY_MD_DSHAP,
        )
        if dynamic_result.status != DYNAMIC_SHAPLEY_STATUS_APPLICABLE:
            assumptions = (
                *effective_config.assumptions,
                *dynamic_result.assumptions,
            )
            result = DAUSResult(
                status=DAUS_STATUS_NOT_APPLICABLE,
                participant_vectors=apply_scores_to_vectors(
                    vectors,
                    _zero_scores(vectors),
                ),
                total_daus_score=Decimal("0"),
                contribution_shares=_zero_scores(vectors),
                used_shapley=False,
                calculation_mode=DAUS_MODE_DYNAMIC_SHAPLEY,
                source_types=_source_types(vectors),
                assumptions=assumptions,
                audit_records=(*input_audits, *dynamic_result.audit_records),
                algorithm_strategy=effective_config.algorithm_strategy,
                dynamic_shapley_result=dynamic_result,
                not_applicable_reason=dynamic_result.not_applicable_reason,
            )
            return _with_result_audit(result, effective_config)
        scores = {
            vector.participant_id: dynamic_result.aggregated_contributions.get(
                vector.participant_id,
                Decimal("0"),
            )
            for vector in vectors
        }
        used_shapley = True
        calculation_mode = DAUS_MODE_DYNAMIC_SHAPLEY
        shapley_assumption = (
            "MD-DShap dynamic Shapley matrix used explicit task-level utility evidence."
        )
    elif (
        effective_config.shapley_mode in {DAUS_SHAPLEY_AUTO, DAUS_SHAPLEY_REQUIRED}
        and has_model_contribution_data
    ):
        scores = calculate_shapley_scores(vectors, effective_config)
        used_shapley = True
        calculation_mode = DAUS_MODE_SHAPLEY
        shapley_assumption = (
            "DAUS Shapley mode used explicit field/model contribution evidence."
        )
    else:
        scores = {
            vector.participant_id: vector.adjusted_utility
            for vector in vectors
        }
        used_shapley = False
        calculation_mode = DAUS_MODE_ADJUSTED_UTILITY
        shapley_assumption = (
            "No complete field/model contribution evidence was supplied; DAUS used "
            "deterministic adjusted-utility contribution mode."
        )

    vectors_with_scores = apply_scores_to_vectors(vectors, scores)
    total_score = sum(vector.daus_score for vector in vectors_with_scores)
    contribution_shares = {
        vector.participant_id: vector.contribution_share
        for vector in vectors_with_scores
    }
    assumptions = (*effective_config.assumptions, shapley_assumption)
    if dynamic_result is not None:
        assumptions = (*assumptions, *dynamic_result.assumptions)
    status = DAUS_STATUS_APPLICABLE
    not_applicable_reason = ""
    if total_score <= 0:
        status = DAUS_STATUS_NOT_APPLICABLE
        not_applicable_reason = "total DAUS score is zero"
        assumptions = (
            *assumptions,
            "DAUS did not create hidden equal shares when total score was zero.",
        )

    result = DAUSResult(
        status=status,
        participant_vectors=vectors_with_scores,
        total_daus_score=total_score,
        contribution_shares=contribution_shares,
        used_shapley=used_shapley,
        calculation_mode=calculation_mode,
        source_types=_source_types(vectors_with_scores),
        assumptions=assumptions,
        audit_records=(
            *input_audits,
            *((dynamic_result.audit_records) if dynamic_result is not None else ()),
        ),
        algorithm_strategy=effective_config.algorithm_strategy,
        dynamic_shapley_result=dynamic_result,
        not_applicable_reason=not_applicable_reason,
    )
    return _with_result_audit(result, effective_config)


def _normalize_computation_input(
    item: DAUSContributionInput | UtilityComputationInput,
) -> UtilityComputationInput:
    if isinstance(item, UtilityComputationInput):
        return item
    if not isinstance(item, DAUSContributionInput):
        raise ValueError("calculate_daus requires contribution evidence inputs.")
    source_type = item.contribution_source_type
    confidence_level = item.confidence_level
    evidence = item.evidence
    adjustment_signals = (
        ContributionSignal(
            "quality",
            item.quality_score,
            source_type,
            confidence_level,
            evidence,
        ),
        ContributionSignal(
            "coverage",
            item.coverage_score,
            source_type,
            confidence_level,
            evidence,
        ),
        ContributionSignal(
            "scarcity",
            item.scarcity_score,
            source_type,
            confidence_level,
            evidence,
        ),
        ContributionSignal(
            "sample",
            item.sample_score,
            source_type,
            confidence_level,
            evidence,
        ),
    )
    return UtilityComputationInput(
        subject=ContributionSubject(subject_id=item.participant_id, label=item.role),
        measured_contribution_units=item.measured_contribution_units,
        context_factor=item.scenario_factor,
        adjustment_signals=adjustment_signals,
        model_contribution_score=item.model_contribution_score,
        expert_score=item.expert_score,
        contribution_source_type=source_type,
        confidence_level=confidence_level,
        evidence=evidence,
        assumptions=item.assumptions,
    )


def _reject_duplicate_participants(inputs: tuple[UtilityComputationInput, ...]) -> None:
    seen: set[str] = set()
    duplicates: set[str] = set()
    for contribution_input in inputs:
        if contribution_input.participant_id in seen:
            duplicates.add(contribution_input.participant_id)
        seen.add(contribution_input.participant_id)
    if duplicates:
        duplicate_list = ", ".join(sorted(duplicates))
        raise ValueError(f"duplicate participant_id values are not allowed: {duplicate_list}")


def _source_types(vectors) -> tuple[str, ...]:
    return tuple(sorted({vector.contribution_source_type for vector in vectors}))


def _zero_scores(vectors) -> dict[str, Decimal]:
    return {vector.participant_id: Decimal("0") for vector in vectors}


def _with_result_audit(
    result: UtilityComputationResult,
    config: DAUSUtilityConfig,
) -> UtilityComputationResult:
    return DAUSResult(
        status=result.status,
        participant_vectors=result.participant_vectors,
        total_daus_score=result.total_daus_score,
        contribution_shares=result.contribution_shares,
        used_shapley=result.used_shapley,
        calculation_mode=result.calculation_mode,
        source_types=result.source_types,
        assumptions=result.assumptions,
        audit_records=(*result.audit_records, result_audit_record(result, config)),
        algorithm_strategy=result.algorithm_strategy,
        dynamic_shapley_result=result.dynamic_shapley_result,
        not_applicable_reason=result.not_applicable_reason,
    )
