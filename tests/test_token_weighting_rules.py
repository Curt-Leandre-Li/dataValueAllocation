from __future__ import annotations

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from token_weighting.rules import weight_medical_token
from token_weighting.schemas import MedicalFieldToken


def make_token(
    canonical_name: str,
    medical_domain: str,
    metadata: dict[str, object] | None = None,
) -> MedicalFieldToken:
    return MedicalFieldToken(
        token_id=f"token-{canonical_name}",
        canonical_name=canonical_name,
        raw_field_name=canonical_name.replace("_", " "),
        medical_domain=medical_domain,
        participant_id="participant-1",
        sample_count=20,
        metadata=metadata or {},
    )


def test_token_weights_are_deterministic() -> None:
    token = make_token("tumor_gene_mutation_status", "oncology")

    first = weight_medical_token(token)
    second = weight_medical_token(token)

    assert first == second
    assert first.token_weight == second.token_weight


def test_oncology_weights_tumor_gene_mutation_above_routine_blood() -> None:
    tumor_gene_mutation = weight_medical_token(
        make_token("tumor_gene_mutation_status", "oncology")
    )
    routine_blood = weight_medical_token(
        make_token("routine_blood_count", "oncology")
    )

    assert tumor_gene_mutation.token_weight > routine_blood.token_weight


def test_rare_field_indicator_increases_final_token_weight() -> None:
    common = weight_medical_token(make_token("tumor_gene_mutation_status", "oncology"))
    rare = weight_medical_token(
        make_token("rare_tumor_gene_mutation_status", "oncology")
    )

    assert rare.weight_factors.scarcity_weight > common.weight_factors.scarcity_weight
    assert rare.token_weight > common.token_weight


def test_routine_lab_fields_have_reasonable_weight_outside_oncology() -> None:
    oncology_routine = weight_medical_token(
        make_token("routine_blood_count", "oncology")
    )
    infectious_routine = weight_medical_token(
        make_token("routine_blood_count", "infectious_disease")
    )
    general_routine = weight_medical_token(
        make_token("routine_blood_count", "general_clinical")
    )

    assert infectious_routine.token_weight > 1.0
    assert general_routine.token_weight > 1.0
    assert infectious_routine.token_weight > oncology_routine.token_weight
    assert general_routine.token_weight > oncology_routine.token_weight


def test_metadata_does_not_change_token_weight() -> None:
    baseline = weight_medical_token(
        make_token("routine_blood_count", "general_clinical")
    )
    metadata_weighted = weight_medical_token(
        make_token(
            "routine_blood_count",
            "general_clinical",
            metadata={"hidden_score": 999, "scarcity_weight": 999},
        )
    )

    assert metadata_weighted.weight_factors == baseline.weight_factors
    assert metadata_weighted.token_weight == baseline.token_weight
