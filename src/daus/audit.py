from __future__ import annotations

from decimal import Decimal

from .schemas import (
    DAUS_MODE_DYNAMIC_SHAPLEY,
    DAUSUtilityConfig,
    AuditRecord,
    UtilityComputationInput,
    UtilityComputationResult,
)


def input_audit_record(
    contribution_input: UtilityComputationInput,
    config: DAUSUtilityConfig,
) -> AuditRecord:
    return AuditRecord(
        event_type="input_validated",
        participant_id=contribution_input.participant_id,
        source_type=contribution_input.contribution_source_type,
        confidence_level=contribution_input.confidence_level,
        config=config.public_dict(),
        assumptions=(*config.assumptions, *contribution_input.assumptions),
        evidence=contribution_input.evidence,
        message="DAUS contribution input validated.",
    )


def result_audit_record(
    result: UtilityComputationResult,
    config: DAUSUtilityConfig,
) -> AuditRecord:
    source_type = result.source_types[0] if len(result.source_types) == 1 else "simulation"
    return AuditRecord(
        event_type="result_finalized",
        source_type=source_type,
        confidence_level=_minimum_confidence(result),
        config=config.public_dict(),
        assumptions=result.assumptions,
        message=_result_message(result),
    )


def _minimum_confidence(result: UtilityComputationResult) -> Decimal:
    if not result.participant_vectors:
        return Decimal("0")
    return min(vector.confidence_level for vector in result.participant_vectors)


def _result_message(result: UtilityComputationResult) -> str:
    if result.calculation_mode == DAUS_MODE_DYNAMIC_SHAPLEY:
        return "DAUS result finalized with MD-DShap dynamic Shapley matrix."
    if result.used_shapley:
        return "DAUS result finalized with Shapley marginal contribution."
    return "DAUS result finalized with adjusted-utility contribution mode."
