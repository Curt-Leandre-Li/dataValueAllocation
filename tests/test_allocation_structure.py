from __future__ import annotations

import importlib
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))


MODULE_NAMES = [
    "allocation",
    "allocation.base",
    "allocation.participant_resolver",
    "allocation.contribution_inputs",
    "allocation.utility_function",
    "allocation.shapley_allocator",
    "allocation.allocation_pipeline",
    "allocation.allocation_result",
]

FORBIDDEN_ALLOCATION_IMPORTS = (
    "app",
    "frontend",
    "ingestion",
    "ingestion_v2",
    "mar",
    "pricing",
    "reporting",
    "scripts",
    "valuation",
)


def test_allocation_modules_are_importable() -> None:
    for module_name in MODULE_NAMES:
        module = importlib.import_module(module_name)
        assert module is not None


def test_core_classes_exist() -> None:
    from allocation import (
        AllocationPipeline,
        AllocationResult,
        BaseAllocator,
        CoalitionUtilityFunction,
        ContributionInputBatch,
        ParticipantContributionInput,
        ShapleyAllocator,
        UtilityFunctionBuilder,
    )

    assert BaseAllocator is not None
    assert ContributionInputBatch is not None
    assert ParticipantContributionInput is not None
    assert CoalitionUtilityFunction is not None
    assert ShapleyAllocator is not None
    assert AllocationPipeline is not None
    assert AllocationResult is not None
    assert UtilityFunctionBuilder is not None


def test_allocation_modules_do_not_import_external_pipeline_layers() -> None:
    allocation_files = sorted((SRC_DIR / "allocation").glob("*.py"))

    for path in allocation_files:
        source_lines = path.read_text(encoding="utf-8").splitlines()
        import_lines = [
            line.strip()
            for line in source_lines
            if line.startswith("import ") or line.startswith("from ")
        ]
        for module_name in FORBIDDEN_ALLOCATION_IMPORTS:
            forbidden_imports = (
                f"import {module_name}",
                f"from {module_name}",
            )
            assert not any(
                line.startswith(forbidden_imports) for line in import_lines
            ), f"{path} must not import {module_name}"
