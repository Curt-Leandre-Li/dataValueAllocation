# Allocation Simulation Contract

This contract is partial relative to the authoritative PRD. It documents the
current simulation boundary and the C3 gaps that must be closed before claiming
PRD consistency.

`src/allocation/simulation.py` adds side-by-side allocation simulation without
duplicating the Shuyuan formula, DAUS utility scoring, or reporting behavior.

DAUS is the contribution-utility layer. Shapley/marginal contribution
calculation belongs there when field/model contribution evidence exists.
Allocation consumes the prepared public contribution weights produced by DAUS or
other upstream preparation layers and then applies allocation simulation,
contract constraints, role-pool ratios, and manual confirmation boundaries.

The legacy `AllocationPipeline` remains a prepared-utility compatibility path.
It is not the canonical PRD-facing Shapley simulation interface. PRD-facing
callers must use the named `AllocationPipeline.for_prd_simulation(...)` factory
or `ShapleySimulationAllocator`.

## Public Contracts

Simulation input:

- `AllocationSimulationRequest`
- `AllocationScheme`
- `ParticipantContributionInput` from the existing allocation contract
- `ContributionSourceType`
- `ContractConstraintSet`
- `FixedServiceFee`
- `ParticipantFloor`
- `ParticipantCap`
- `ManualAdjustment`

Simulation output:

- `AllocationSimulationResult`
- `AllocationSchemeResult`
- `ParticipantSchemeAllocation`
- `ServiceFeeAllocation`

Each scheme result includes `scheme_id`, `scheme_name`, `allocator_type`,
`status`, `allocations`, `total_allocated`, `assumptions`, and a
`not_applicable_reason` when a scheme cannot be applied. Scheme results may also
include separate `service_fee_allocations` so fixed service fees are not hidden
inside participant allocations or metadata.

## Contribution Source Typing

`ParticipantContributionInput` now carries explicit PRD provenance through
`contribution_source_type`.

Valid source types are:

- `measured_data`
- `expert_estimate`
- `contract_agreement`
- `simulation`

`contribution_source_label` and `source_assumption` may carry concise public
audit context. For backward compatibility, the default source type is
`expert_estimate`; PRD-facing preparation layers should set the source type
explicitly. `simulation` is allowed only when DAUS or demo preparation clearly
marks the contribution evidence as simulated and not measured.

Source type is provenance only. Allocators must not multiply or otherwise alter
the allocation score based on source type. Participant metadata remains
trace-only and is not a source-type override or scoring channel.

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

`ShapleySimulationAllocator` is the allocation-layer wrapper for already
prepared marginal-contribution values. In the DAUS-aligned architecture, those
values should be produced by DAUS when field/model contribution evidence is
available. The allocator requires explicit marginal contribution values by
participant. When those inputs are missing, it returns `not_applicable` with a
reason instead of fabricating Shapley values from generic participant-level
`model_utility_score`.

Per PRD and DAUS design, Shapley is part of contribution-utility simulation. It
is available only when field-level model contribution estimate inputs exist. It
must not fabricate results from generic participant-level utility scores, and it
must not be described as the final signed contract split.

Contract-ratio allocation is a separate scheme. Final formal allocation may
include negotiation results, authorization scope, contract constraints, and
manual calibration.

### Legacy AllocationPipeline

`AllocationPipeline` can still run the historical prepared-utility path through
the explicit `AllocationPipeline.for_legacy_prepared_utility(...)` factory. That
path builds an additive utility function from prepared participant-level
`model_utility_score` and passes it to the existing `ShapleyAllocator` backend.
Results from this compatibility mode are marked in diagnostics as
`legacy_prepared_utility_allocation`; they are not PRD-facing Shapley simulation
results.

For PRD-facing Shapley semantics, use
`AllocationPipeline.for_prd_simulation(...)`. In that mode the pipeline requires
`ContributionInputBatch.constraints["shapley_input_source"]` to equal
`"field_level_model_contribution_estimate"`. If that explicit source is absent,
the pipeline returns a structured `not_applicable` / input-insufficient
`AllocationResult` with no participant allocation rows and no fabricated money
allocation.

Bare/default `AllocationPipeline(...)` construction is retained only for
pre-C3 compatibility and test fixtures. New PRD-facing code must not use it.

## Contract Constraints

`AllocationScheme` and the allocator entry points accept an optional
`ContractConstraintSet`.

Supported C3c constraints:

- fixed service fee: `FixedServiceFee(recipient_id, amount, reason)`;
- floor: `ParticipantFloor(participant_id, minimum_amount, reason)`;
- cap: `ParticipantCap(participant_id, maximum_amount, reason)`;
- manual calibration: `ManualAdjustment(participant_id, amount_delta, reason,
  approver)`.

Fixed service fees are deducted from the total revenue pool before participant
distribution and are recorded separately as `ServiceFeeAllocation` rows. For
applicable schemes:

```text
total_allocated = participant_allocations + service_fee_allocations
```

Floor and cap constraints are applied to participant allocations after the base
scheme allocation. The implementation redistributes remaining participant-pool
amounts among unconstrained participants and preserves conservation. Impossible
floor/cap configurations return `not_applicable` with an
`invalid_configuration` reason rather than producing negative or non-conserved
allocations.

Manual calibration is applied after floor/cap handling. Each adjustment must
record `amount_delta`, `reason`, and `approver`. Manual adjustments must sum to
zero across participants. Non-conserving or negative-result adjustments return
`not_applicable` with an `invalid_manual_adjustment` reason.

These constraints support simulation and negotiation. They do not by themselves
confirm a final signed contract split.

## Conservation Rule

Applicable schemes allocate the full distributable pool. The implementation
uses `Decimal`; no rounding policy is applied. The final participant receives
any exact Decimal remainder caused by repeating-ratio arithmetic so the scheme
total remains equal to the distributable pool. When fixed service fees exist,
the participant pool is conserved together with the separate service-fee rows.

## Boundaries

Allocation simulation does not parse uploads, recompute Shuyuan metering,
recompute DAUS utility scoring, consume quality score as a hidden channel, read
metadata as scoring evidence, generate reports, or change reporting behavior.
Reporting should consume these public result objects only if a later reporting
phase explicitly adds support.

## Remaining PRD Boundary

C3c implements contribution source typing and contract-constraint simulation
inside allocation. Final formal allocation still depends on negotiation,
authorization scope, and human/manual confirmation outside this allocation
module.
