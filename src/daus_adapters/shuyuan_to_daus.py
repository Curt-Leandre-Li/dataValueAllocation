from __future__ import annotations

from decimal import Decimal
from typing import Any

try:
    from daus import ContributionSignal, ContributionSubject, UtilityComputationInput
    from daus.schemas import require_text
except ModuleNotFoundError as exc:
    if exc.name != "daus":
        raise
    from src.daus import (
        ContributionSignal,
        ContributionSubject,
        UtilityComputationInput,
    )
    from src.daus.schemas import require_text

from .schemas import ShuyuanDausEvidence


def shuyuan_evidence_to_daus_input(
    evidence: ShuyuanDausEvidence,
) -> UtilityComputationInput:
    """Map project Shuyuan evidence into domain-neutral DAUS Core input."""

    return UtilityComputationInput(
        subject=ContributionSubject(
            subject_id=evidence.participant_id,
            label=evidence.role,
        ),
        measured_contribution_units=evidence.measured_shuyuan,
        context_factor=evidence.scenario_factor,
        adjustment_signals=(
            _project_signal("quality", evidence.quality_score, evidence),
            _project_signal("coverage", evidence.coverage_score, evidence),
            _project_signal("scarcity", evidence.scarcity_score, evidence),
            _project_signal("sample", evidence.sample_score, evidence),
        ),
        model_contribution_score=evidence.model_contribution_score,
        expert_score=evidence.expert_score,
        contribution_source_type=evidence.contribution_source_type,
        confidence_level=evidence.confidence_level,
        evidence=evidence.evidence,
        assumptions=evidence.assumptions,
    )


def legacy_signal_to_daus_input(signal: Any) -> UtilityComputationInput:
    """Translate legacy shuyuan_metering.daus signal objects to DAUS Core."""

    required_components = {
        "scenario_fit_score": signal.scenario_fit_score,
        "coverage_score": signal.coverage_score,
        "scarcity_score": signal.scarcity_score,
        "trust_score": signal.trust_score,
    }
    missing = tuple(name for name, value in required_components.items() if value is None)
    if missing:
        raise ValueError(f"missing required DAUS component(s): {', '.join(missing)}")
    if signal.scenario_fit_score <= 0:
        raise ValueError("scenario_fit_score must be positive for canonical DAUS.")

    return shuyuan_evidence_to_daus_input(
        ShuyuanDausEvidence(
            participant_id=signal.participant_id,
            role=signal.participant_display_name or signal.participant_id,
            measured_shuyuan=signal.total_measured_shuyuan_cost,
            quality_score=signal.trust_score * Decimal("100"),
            scenario_factor=signal.scenario_fit_score,
            coverage_score=signal.coverage_score * Decimal("100"),
            scarcity_score=signal.scarcity_score * Decimal("100"),
            sample_score=Decimal("100") if signal.sample_count > 0 else Decimal("0"),
            expert_score=signal.trust_score * Decimal("100"),
            contribution_source_type=signal.contribution_source_type,
            confidence_level=signal.trust_score,
            evidence=require_text(
                signal.contribution_source_label or "legacy DAUS compatibility input",
                "contribution_source_label",
            ),
            assumptions=(
                signal.source_assumption
                or "legacy DAUS compatibility input mapped by project adapter",
            ),
            metadata=signal.metadata,
        )
    )


def _project_signal(
    signal_name: str,
    score,
    evidence: ShuyuanDausEvidence,
) -> ContributionSignal:
    return ContributionSignal(
        signal_name=signal_name,
        score=score,
        source_type=evidence.contribution_source_type,
        confidence_level=evidence.confidence_level,
        evidence=evidence.evidence,
    )
