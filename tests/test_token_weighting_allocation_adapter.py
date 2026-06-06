from __future__ import annotations

import ast
import importlib
from pathlib import Path
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import shuyuan_metering


def test_token_weighting_adapter_delegates_to_shuyuan_metering() -> None:
    sys.modules.pop("token_weighting.adapter", None)

    with pytest.warns(DeprecationWarning):
        legacy_adapter = importlib.import_module("token_weighting.adapter")

    assert (
        legacy_adapter.measurement_results_to_contribution_input_batch
        is shuyuan_metering.measurement_results_to_contribution_input_batch
    )
    assert (
        legacy_adapter.weighted_tokens_to_contribution_input_batch
        is shuyuan_metering.weighted_shuyuan_to_contribution_input_batch
    )


def test_token_weighting_source_does_not_import_forbidden_modules() -> None:
    forbidden_roots = {
        "auth",
        "bert",
        "database",
        "deployment",
        "frontend",
        "llm",
        "mar",
        "openai",
        "pricing",
        "requests",
        "sklearn",
        "tensorflow",
        "torch",
        "transformers",
        "valuation",
    }

    for path in sorted((SRC_DIR / "token_weighting").glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported_roots = {alias.name.split(".")[0] for alias in node.names}
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported_roots = {node.module.split(".")[0]}
            else:
                continue

            assert imported_roots.isdisjoint(forbidden_roots), path
