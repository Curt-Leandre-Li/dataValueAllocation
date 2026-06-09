from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
import textwrap


ROOT = Path(__file__).resolve().parents[1]


def run_python(source: str) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return subprocess.run(
        [sys.executable, "-c", textwrap.dedent(source)],
        cwd=ROOT,
        env=env,
        text=True,
        capture_output=True,
        check=True,
    )


def test_top_level_daus_core_import_does_not_import_project_packages() -> None:
    result = run_python(
        """
import sys
sys.path.insert(0, "src")
import daus
for forbidden in ("allocation", "shuyuan_metering", "reporting", "demo_ui"):
    if forbidden in sys.modules:
        raise SystemExit(f"forbidden import loaded: {forbidden}")
print("top-level DAUS core boundary OK")
"""
    )

    assert "top-level DAUS core boundary OK" in result.stdout


def test_src_namespace_daus_core_import_does_not_import_project_packages() -> None:
    result = run_python(
        """
import src.daus
import sys
for forbidden in (
    "src.allocation",
    "src.shuyuan_metering",
    "src.reporting",
    "demo_ui",
):
    if forbidden in sys.modules:
        raise SystemExit(f"forbidden import loaded: {forbidden}")
print("src namespace DAUS core boundary OK")
"""
    )

    assert "src namespace DAUS core boundary OK" in result.stdout


def test_adapter_layer_can_import_allocation_contracts_when_used() -> None:
    result = run_python(
        """
import sys
from decimal import Decimal
sys.path.insert(0, "src")
from daus import (
    ContributionSignal,
    ContributionSubject,
    UtilityComputationInput,
    calculate_daus,
)
from daus_adapters.daus_to_allocation import daus_result_to_contribution_input_batch
result = calculate_daus((
    UtilityComputationInput(
        subject=ContributionSubject(subject_id="a", label="Participant A"),
        measured_contribution_units=Decimal("1"),
        context_factor=Decimal("1"),
        adjustment_signals=(
            ContributionSignal("quality", Decimal("100"), "simulation", Decimal("0.5"), "fixture"),
            ContributionSignal("coverage", Decimal("100"), "simulation", Decimal("0.5"), "fixture"),
            ContributionSignal("scarcity", Decimal("100"), "simulation", Decimal("0.5"), "fixture"),
            ContributionSignal("sample", Decimal("100"), "simulation", Decimal("0.5"), "fixture"),
        ),
        contribution_source_type="simulation",
        confidence_level=Decimal("0.5"),
        evidence="adapter import boundary fixture",
    ),
))
batch = daus_result_to_contribution_input_batch(result)
assert batch.participant_inputs[0].participant_id == "a"
print("adapter boundary OK")
"""
    )

    assert "adapter boundary OK" in result.stdout
