from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
import textwrap


ROOT = Path(__file__).resolve().parents[1]

REQUIRED_EXPORTS = [
    "StandardMedicalField",
    "BaseShuyuanMapping",
    "ScenarioCoefficient",
    "QualityAdjustmentFactor",
    "ShuyuanMeasurementInput",
    "ShuyuanMeasurementResult",
    "measure_shuyuan_batch",
    "aggregate_measurement_results",
    "measurement_results_to_contribution_input_batch",
]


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


def public_export_check(import_statement: str, success_message: str) -> str:
    required_literal = repr(REQUIRED_EXPORTS)
    return f"""
{import_statement}
required = {required_literal}
missing = [name for name in required if not hasattr(sm, name)]
if missing:
    raise SystemExit(f"Missing public exports: {{missing}}")
print("{success_message}")
"""


def test_repository_root_namespace_import_exposes_public_contracts() -> None:
    result = run_python(
        public_export_check(
            "import src.shuyuan_metering as sm",
            "src.shuyuan_metering import OK",
        )
    )

    assert "src.shuyuan_metering import OK" in result.stdout


def test_src_path_top_level_import_exposes_public_contracts() -> None:
    result = run_python(
        public_export_check(
            'import sys\nsys.path.insert(0, "src")\nimport shuyuan_metering as sm',
            "shuyuan_metering import OK",
        )
    )

    assert "shuyuan_metering import OK" in result.stdout


def test_token_weighting_top_level_shim_import_still_works() -> None:
    result = run_python(
        """
import sys
sys.path.insert(0, "src")
import token_weighting
print("token_weighting shim import OK")
"""
    )

    assert "token_weighting shim import OK" in result.stdout


def test_token_weighting_namespace_shim_import_still_works() -> None:
    result = run_python(
        """
import src.token_weighting
print("src.token_weighting shim import OK")
"""
    )

    assert "src.token_weighting shim import OK" in result.stdout
