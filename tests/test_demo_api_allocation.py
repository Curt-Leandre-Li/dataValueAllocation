from __future__ import annotations

from decimal import Decimal
import json
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from demo_api.allocation_simulation import simulate_allocation


def request_payload() -> dict[str, object]:
    return {
        "scenario_id": "oncology_precision",
        "record_count": 10,
        "selected_shuyuan_items": (
            {"id": "gene", "label": "Gene", "shuyuan_cost": 25},
            {"id": "pathology", "label": "Pathology", "shuyuan_cost": 10},
        ),
        "shuyuan_unit_price": 2,
        "participants": (
            {
                "participant_id": "source-a",
                "participant_display_name": "Source A",
                "shuyuan_contribution": 60,
                "contract_ratio": "0.50",
                "metadata": {"trace": "first"},
            },
            {
                "participant_id": "source-b",
                "participant_display_name": "Source B",
                "shuyuan_contribution": 40,
                "contract_ratio": "0.50",
                "metadata": {"trace": "second"},
            },
        ),
    }


def test_simulate_allocation_returns_local_demo_contract() -> None:
    result = simulate_allocation(request_payload())

    assert result["status"] == "applicable"
    assert result["data_disclosure"] == "local_demo_api_only_no_real_patient_data"
    assert result["metrics"] == {
        "participant_count": 2,
        "selected_shuyuan_cost": "35",
        "total_shuyuan": "350",
        "estimated_revenue_pool": "700",
    }
    assert result["revenue_pools"] == {
        "source_pool": "210.00",
        "processor_pool": "280.00",
        "application_pool": "210.00",
    }

    by_scheme = {scheme["scheme_id"]: scheme for scheme in result["schemes"]}
    assert tuple(by_scheme) == (
        "weighted_contribution",
        "contract_ratio",
        "shapley_simulation",
    )
    assert by_scheme["weighted_contribution"]["status"] == "applicable"
    assert by_scheme["contract_ratio"]["status"] == "applicable"
    assert by_scheme["shapley_simulation"]["status"] == "not_applicable"
    assert "field-level marginal contribution inputs" in (
        by_scheme["shapley_simulation"]["not_applicable_reason"]
    )

    weighted_allocations = by_scheme["weighted_contribution"]["allocations"]
    assert weighted_allocations[0]["participant_id"] == "source-a"
    assert weighted_allocations[0]["allocated_amount"] == "126.000"
    assert weighted_allocations[1]["allocated_amount"] == "84.000"


def test_zero_contribution_returns_not_applicable_without_equal_split() -> None:
    payload = request_payload()
    payload["participants"] = (
        {
            "participant_id": "source-a",
            "participant_display_name": "Source A",
            "shuyuan_contribution": 0,
            "contract_ratio": "0.50",
        },
        {
            "participant_id": "source-b",
            "participant_display_name": "Source B",
            "shuyuan_contribution": 0,
            "contract_ratio": "0.50",
        },
    )

    result = simulate_allocation(payload)
    weighted = next(
        scheme for scheme in result["schemes"]
        if scheme["scheme_id"] == "weighted_contribution"
    )

    assert weighted["status"] == "not_applicable"
    assert weighted["allocations"] == []
    assert "total contribution must be positive" in weighted["not_applicable_reason"]


def test_md_dshap_payload_returns_applicable_shapley_scheme() -> None:
    payload = request_payload()
    payload["algorithm_strategy"] = "md_dshap"
    payload["md_dshap_tasks"] = (
        {
            "task_id": "oncology_precision_task",
            "task_label": "Oncology precision demo task",
            "participant_ids": ("source-a", "source-b"),
            "task_weight": "1",
            "utility_by_coalition": (
                {"coalition": (), "utility": "0"},
                {"coalition": ("source-a",), "utility": "40"},
                {"coalition": ("source-b",), "utility": "60"},
                {"coalition": ("source-a", "source-b"), "utility": "100"},
            ),
        },
    )

    result = simulate_allocation(payload)

    by_scheme = {scheme["scheme_id"]: scheme for scheme in result["schemes"]}
    shapley = by_scheme["shapley_simulation"]
    by_allocation = {
        allocation["participant_id"]: allocation
        for allocation in shapley["allocations"]
    }

    assert result["diagnostics"]["algorithm_strategy"] == "md_dshap"
    assert result["diagnostics"]["md_dshap"]["status"] == "applicable"
    assert shapley["status"] == "applicable"
    assert shapley["scheme_name"] == "MD-DShap contribution matrix"
    assert by_allocation["source-a"]["raw_contribution"] == "40.0"
    assert by_allocation["source-a"]["allocated_amount"] == "84.000"
    assert by_allocation["source-b"]["raw_contribution"] == "60.0"
    assert by_allocation["source-b"]["allocated_amount"] == "126.000"
    assert any("MD-DShap" in assumption for assumption in shapley["assumptions"])


def test_metadata_does_not_affect_allocation_response() -> None:
    first = simulate_allocation(request_payload())
    second_payload = request_payload()
    second_payload["participants"] = (
        {
            "participant_id": "source-a",
            "participant_display_name": "Source A",
            "shuyuan_contribution": 60,
            "contract_ratio": "0.50",
            "metadata": {"trace": "changed", "nested": {"debug": "not scoring"}},
        },
        {
            "participant_id": "source-b",
            "participant_display_name": "Source B",
            "shuyuan_contribution": 40,
            "contract_ratio": "0.50",
            "metadata": {"trace": "changed"},
        },
    )
    second = simulate_allocation(second_payload)

    assert first["schemes"] == second["schemes"]


def test_quality_fields_are_rejected_recursively() -> None:
    payload = request_payload()
    payload["participants"] = (
        {
            "participant_id": "source-a",
            "participant_display_name": "Source A",
            "shuyuan_contribution": 60,
            "contract_ratio": "0.50",
            "metadata": {"nested": {"quality_score": 99}},
        },
    )

    with pytest.raises(ValueError, match="quality_score must not be supplied"):
        simulate_allocation(payload)


def test_invalid_json_compatible_payload_is_rejected() -> None:
    with pytest.raises(ValueError, match="participants must include at least one item"):
        simulate_allocation({**request_payload(), "participants": ()})


def test_response_is_json_serializable() -> None:
    result = simulate_allocation(request_payload())

    encoded = json.dumps(result, ensure_ascii=False, sort_keys=True)

    assert "weighted_contribution" in encoded
    assert "Decimal" not in encoded
