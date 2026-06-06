from __future__ import annotations

import warnings

try:
    from shuyuan_metering.adapter import (
        measurement_results_to_contribution_input_batch,
        to_contribution_input_batch,
        to_participant_contribution_inputs,
        weighted_shuyuan_to_contribution_input_batch,
    )
except ModuleNotFoundError as exc:
    if exc.name != "shuyuan_metering":
        raise
    from ..shuyuan_metering.adapter import (
        measurement_results_to_contribution_input_batch,
        to_contribution_input_batch,
        to_participant_contribution_inputs,
        weighted_shuyuan_to_contribution_input_batch,
    )


warnings.warn(
    "token_weighting.adapter is deprecated; use shuyuan_metering.adapter.",
    DeprecationWarning,
    stacklevel=2,
)

weighted_tokens_to_contribution_input_batch = weighted_shuyuan_to_contribution_input_batch

__all__ = [
    "measurement_results_to_contribution_input_batch",
    "to_contribution_input_batch",
    "to_participant_contribution_inputs",
    "weighted_tokens_to_contribution_input_batch",
]
