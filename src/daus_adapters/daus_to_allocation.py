from __future__ import annotations

try:
    from daus import UtilityComputationResult
except ModuleNotFoundError as exc:
    if exc.name != "daus":
        raise
    from src.daus import UtilityComputationResult


def daus_result_to_contribution_input_batch(
    result: UtilityComputationResult,
    *,
    total_amount: float | None = None,
):
    ContributionInputBatch, ParticipantContributionInput = _allocation_contracts()
    participant_inputs = tuple(
        ParticipantContributionInput(
            participant_id=vector.participant_id,
            participant_display_name=vector.role,
            model_utility_score=float(vector.daus_score),
            contribution_source_type=vector.contribution_source_type,
            contribution_source_label="DAUS contribution utility score",
            source_assumption=(
                "DAUS score is contribution-utility evidence for negotiation "
                "and simulation, not a final contract split."
            ),
            metadata={
                "daus_calculation_mode": result.calculation_mode,
                "daus_used_shapley": result.used_shapley,
                "daus_status": result.status,
            },
        )
        for vector in result.participant_vectors
    )
    return ContributionInputBatch(
        participant_inputs=participant_inputs,
        total_amount=total_amount,
        metadata={
            "daus_status": result.status,
            "daus_calculation_mode": result.calculation_mode,
        },
    )


def _allocation_contracts():
    if __package__ and __package__.startswith("src."):
        from src.allocation import ContributionInputBatch, ParticipantContributionInput

        return ContributionInputBatch, ParticipantContributionInput
    try:
        from allocation import ContributionInputBatch, ParticipantContributionInput
    except ModuleNotFoundError as exc:
        if exc.name != "allocation":
            raise
        from src.allocation import ContributionInputBatch, ParticipantContributionInput
    return ContributionInputBatch, ParticipantContributionInput
