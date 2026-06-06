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


def test_token_weighting_aggregator_delegates_to_shuyuan_metering() -> None:
    sys.modules.pop("token_weighting.aggregator", None)

    with pytest.warns(DeprecationWarning):
        legacy_aggregator = importlib.import_module("token_weighting.aggregator")

    assert (
        legacy_aggregator.aggregate_measurement_results
        is shuyuan_metering.aggregate_measurement_results
    )
    assert (
        legacy_aggregator.aggregate_weighted_tokens
        is shuyuan_metering.aggregate_weighted_shuyuan
    )
