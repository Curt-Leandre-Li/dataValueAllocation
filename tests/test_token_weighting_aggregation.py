from __future__ import annotations

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from token_weighting.aggregator import aggregate_weighted_tokens
from token_weighting.schemas import (
    MedicalFieldToken,
    TokenWeightFactors,
    WeightedMedicalToken,
)


def weighted_token(
    token_id: str,
    participant_id: str,
    sample_count: int,
    token_weight: float,
) -> WeightedMedicalToken:
    return WeightedMedicalToken(
        token=MedicalFieldToken(
            token_id=token_id,
            canonical_name=token_id,
            raw_field_name=token_id,
            medical_domain="general_clinical",
            participant_id=participant_id,
            sample_count=sample_count,
        ),
        weight_factors=TokenWeightFactors(
            clinical_value_weight=token_weight,
            model_contribution_weight=1.0,
            scarcity_weight=1.0,
        ),
    )


def test_participant_level_aggregation_works() -> None:
    contributions = aggregate_weighted_tokens(
        (
            weighted_token("lab-a", "participant-2", 12, 3.0),
            weighted_token("lab-b", "participant-1", 10, 2.0),
            weighted_token("lab-c", "participant-1", 15, 4.0),
        ),
        participant_display_names={"participant-1": "Participant One"},
    )

    assert [contribution.participant_id for contribution in contributions] == [
        "participant-1",
        "participant-2",
    ]

    participant_one = contributions[0]
    assert participant_one.participant_display_name == "Participant One"
    assert participant_one.total_token_weight == 6.0
    assert participant_one.model_utility_score == 6.0
    assert participant_one.sample_count == 15
    assert participant_one.feature_count == 2
    assert participant_one.metadata == {
        "medical_domains": ("general_clinical",),
        "token_ids": ("lab-b", "lab-c"),
    }

    participant_two = contributions[1]
    assert participant_two.total_token_weight == 3.0
    assert participant_two.sample_count == 12
    assert participant_two.feature_count == 1
