from __future__ import annotations

import importlib
from pathlib import Path
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import shuyuan_metering


def import_legacy_module(module_name: str):
    sys.modules.pop(module_name, None)
    with pytest.warns(DeprecationWarning):
        return importlib.import_module(module_name)


def test_token_weighting_rules_delegates_to_shuyuan_metering() -> None:
    legacy_rules = import_legacy_module("token_weighting.rules")

    assert legacy_rules.measure_shuyuan is shuyuan_metering.measure_shuyuan
    assert legacy_rules.measure_shuyuan_batch is shuyuan_metering.measure_shuyuan_batch
    assert legacy_rules.weight_medical_token is shuyuan_metering.weight_medical_shuyuan


def test_token_weighting_rules_has_no_independent_measurement_formula() -> None:
    source = (SRC_DIR / "token_weighting" / "rules.py").read_text(encoding="utf-8")

    assert "from shuyuan_metering.rules import" in source
    assert "def measure_shuyuan" not in source
    assert "base_shuyuan * scenario_coefficient * quality_adjustment_factor" not in source
