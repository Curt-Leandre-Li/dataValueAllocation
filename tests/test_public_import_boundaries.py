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


def test_repository_root_namespace_allocation_import_works() -> None:
    result = run_python(
        """
        import src.allocation as allocation

        required = [
            "AllocationPipeline",
            "ContributionInputBatch",
            "WeightedContributionAllocator",
            "ContractRatioAllocator",
            "ShapleySimulationAllocator",
        ]
        missing = [name for name in required if not hasattr(allocation, name)]
        if missing:
            raise SystemExit(f"Missing allocation exports: {missing}")
        print("src.allocation import OK")
        """
    )

    assert "src.allocation import OK" in result.stdout


def test_repository_root_namespace_reporting_import_works() -> None:
    result = run_python(
        """
        import src.reporting as reporting

        required = [
            "ReportingArtifact",
            "ReportingArtifactManifest",
            "ReportingRunInput",
            "ShuyuanReportingBundle",
            "write_shuyuan_reporting_artifacts",
        ]
        missing = [name for name in required if not hasattr(reporting, name)]
        if missing:
            raise SystemExit(f"Missing reporting exports: {missing}")
        print("src.reporting import OK")
        """
    )

    assert "src.reporting import OK" in result.stdout


def test_repository_root_namespace_daus_md_dshap_import_works() -> None:
    result = run_python(
        """
        import src.daus as daus

        required = [
            "DynamicShapleyTask",
            "ShapleyContributionMatrix",
            "DynamicShapleyResult",
            "DynamicShapleyCache",
            "calculate_dynamic_shapley_matrix",
        ]
        missing = [name for name in required if not hasattr(daus, name)]
        if missing:
            raise SystemExit(f"Missing DAUS exports: {missing}")
        print("src.daus MD-DShap import OK")
        """
    )

    assert "src.daus MD-DShap import OK" in result.stdout


def test_src_path_top_level_allocation_import_works() -> None:
    result = run_python(
        """
        import sys
        sys.path.insert(0, "src")
        import allocation

        required = [
            "AllocationPipeline",
            "ContributionInputBatch",
            "WeightedContributionAllocator",
            "ContractRatioAllocator",
            "ShapleySimulationAllocator",
        ]
        missing = [name for name in required if not hasattr(allocation, name)]
        if missing:
            raise SystemExit(f"Missing allocation exports: {missing}")
        print("allocation import OK")
        """
    )

    assert "allocation import OK" in result.stdout


def test_src_path_top_level_reporting_import_works() -> None:
    result = run_python(
        """
        import sys
        sys.path.insert(0, "src")
        import reporting

        required = [
            "ReportingArtifact",
            "ReportingArtifactManifest",
            "ReportingRunInput",
            "ShuyuanReportingBundle",
            "write_shuyuan_reporting_artifacts",
        ]
        missing = [name for name in required if not hasattr(reporting, name)]
        if missing:
            raise SystemExit(f"Missing reporting exports: {missing}")
        print("reporting import OK")
        """
    )

    assert "reporting import OK" in result.stdout


def test_src_path_top_level_daus_md_dshap_import_works() -> None:
    result = run_python(
        """
        import sys
        sys.path.insert(0, "src")
        import daus

        required = [
            "DynamicShapleyTask",
            "ShapleyContributionMatrix",
            "DynamicShapleyResult",
            "DynamicShapleyCache",
            "calculate_dynamic_shapley_matrix",
        ]
        missing = [name for name in required if not hasattr(daus, name)]
        if missing:
            raise SystemExit(f"Missing DAUS exports: {missing}")
        print("daus MD-DShap import OK")
        """
    )

    assert "daus MD-DShap import OK" in result.stdout
