# Allocation Simulation Contract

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

Manual adjustments, fixed service fees, floors, and caps are not implemented in
this phase. If added later, manual adjustments must record reason, amount, and
approver.
