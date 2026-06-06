# Allocation Simulation Contract

This contract is partial relative to the authoritative PRD. It documents the
current simulation boundary and the C3 gaps that must be closed before claiming
PRD consistency.

`src/allocation/simulation.py` adds side-by-side allocation simulation without
changing the existing `AllocationPipeline` or Shapley backend.

## Public Contracts

Simulation input:

- `AllocationSimulationRequest`
- `AllocationScheme`
- `ParticipantContributionInput` from the existing allocation contract

Simulation output:

- `AllocationSimulationResult`
- `AllocationSchemeResult`
- `ParticipantSchemeAllocation`

Each scheme result includes `scheme_id`, `scheme_name`, `allocator_type`,
`status`, `allocations`, `total_allocated`, `assumptions`, and a
`not_applicable_reason` when a scheme cannot be applied.

## Allocator Types

### WeightedContributionAllocator

`WeightedContributionAllocator` uses only the explicit public contribution value
already present on `ParticipantContributionInput.model_utility_score`. Upstream
Shuyuan metering may provide this value through the frozen adapter boundary as a
summed `measured_shuyuan_cost`.

It rejects negative contribution values. If the total contribution is zero or
invalid, it returns `not_applicable` and does not allocate by a hidden equal
split.

Participant metadata is ignored for scoring.

### ContractRatioAllocator

`ContractRatioAllocator` uses configured participant ratios. Ratios must be
non-negative, configured for every participant, and sum to 1. The allocator does
not embed a fixed demo ratio as immutable logic.

### ShapleySimulationAllocator

The existing `ShapleyAllocator` remains the concrete Shapley backend for the
stable allocation pipeline. `ShapleySimulationAllocator` is a simulation wrapper
that requires explicit field-level marginal contribution estimates. When those
inputs are missing, it returns `not_applicable` with a reason instead of
fabricating Shapley values.

Per PRD, Shapley is part of allocation simulation. It is available only when
field-level model contribution estimate inputs exist. It must not fabricate
results from generic participant-level utility scores, and it must not be
described as the final signed contract split.

Contract-ratio allocation is a separate scheme. Final formal allocation may
include negotiation results, authorization scope, contract constraints, and
manual calibration.

## Conservation Rule

Applicable schemes allocate the full distributable pool. The implementation
uses `Decimal`; no rounding policy is applied. The final participant receives
any exact Decimal remainder caused by repeating-ratio arithmetic so the scheme
total remains equal to the distributable pool.

## Boundaries

Allocation simulation does not parse uploads, recompute Shuyuan metering,
consume quality score as a hidden channel, read metadata as scoring evidence,
generate reports, or change reporting behavior. Reporting should consume these
public result objects only if a later reporting phase explicitly adds support.

## Current PRD Gaps

- Fixed service fees are missing or partial.
- Floors are missing or partial.
- Caps are missing or partial.
- Manual calibration reason, adjustment magnitude, and approver are missing or
  partial.

If manual adjustment is added later, it must record reason, amount/magnitude,
and approver.
