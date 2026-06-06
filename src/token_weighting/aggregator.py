from __future__ import annotations

import warnings

try:
    from shuyuan_metering.aggregator import (
        aggregate_measurement_results,
        aggregate_weighted_shuyuan,
    )
except ModuleNotFoundError as exc:
    if exc.name != "shuyuan_metering":
        raise
    from ..shuyuan_metering.aggregator import (
        aggregate_measurement_results,
        aggregate_weighted_shuyuan,
    )


warnings.warn(
    "token_weighting.aggregator is deprecated; use shuyuan_metering.aggregator.",
    DeprecationWarning,
    stacklevel=2,
)

aggregate_weighted_tokens = aggregate_weighted_shuyuan

__all__ = [
    "aggregate_measurement_results",
    "aggregate_weighted_tokens",
]
