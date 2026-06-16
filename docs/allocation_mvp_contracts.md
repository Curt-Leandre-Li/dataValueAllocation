# Allocation MVP Contracts

This MVP keeps allocation boundaries explicit so the code can later grow into a
platform without turning the current workflow into a one-off demo script.

This document is partial relative to the authoritative PRD. The current stable
`AllocationPipeline` path is a prepared-input allocation contract, not a claim
that PRD-complete allocation simulation and final formal allocation are done.
The pipeline's default Shapley-style backend path is retained only as
legacy/prepared-utility compatibility.
Canonical PRD-facing callers must use the named
`AllocationPipeline.for_prd_simulation(...)` factory or the allocation
simulation layer.

## Current Execution Path

```text
ContributionInputBatch
  -> AllocationPipeline.run()
  -> BaseParticipantResolver.resolve()
  -> UtilityFunctionBuilder.build()
  -> ShapleyAllocator.allocate()
  -> AllocationResult
```

## Module Ownership

`allocation` owns prepared contribution inputs, participant resolution, utility
function contracts, contribution computation, allocation weights, and allocation
results.

`allocation` must not own upload parsing, archive reading, schema detection,
frontend display state, report formatting, pricing, Shuyuan valuation, MAR logic,
or quality-weight calculation.

Future `ingestion_v2` should own archive reading, table profiling, schema
planning, canonical dataset building, and readiness checks. Its output should be
a standardized allocation-ready dataset, not raw uploaded rows.

Future `reporting` should read standardized outputs only, especially
`AllocationResult` and run-summary artifacts. It should not read ingestion
temporary structures or allocator internals.

Future frontend code should consume backend contracts only. It should not infer
business success, readiness, or allocation validity from local UI state.

Future scripts should orchestrate the workflow. They should not contain
business rules, schema planning logic, allocation algorithms, or report
generation internals.

## Allocation Input Contract

`ParticipantContributionInput` is limited to prepared participant-level signals:

- `participant_id`
- `participant_display_name`
- `sample_count`
- `feature_count`
- `model_utility_score`
- `contribution_source_type`
- `contribution_source_label`
- `source_assumption`
- `metadata`

`ContributionInputBatch` groups these inputs with `total_amount`, metadata, and
contract-backed constraints.

Valid `contribution_source_type` values are `measured_data`,
`expert_estimate`, `contract_agreement`, and `simulation`. The source type is
provenance for assumptions and audit. It is not a multiplier and must not alter
contribution scores or allocation amounts. The backward-compatible default is
`expert_estimate`; PRD-facing preparation paths should set it explicitly.
`simulation` must be used only when DAUS or demo preparation clearly labels the
contribution evidence as simulated rather than measured.

Metadata is resolver context, not a scoring input. `AllocationPipeline` strips
batch and participant metadata before utility-function building and allocation
so metadata cannot act as a hidden scoring channel.

Explicit exclusions:

- no quality score or quality weight
- no raw uploaded file content
- no parsed spreadsheet rows
- no dataset-specific column names
- no frontend display state

## Current Shuyuan Metering Contract

The canonical preparation package is now `src/shuyuan_metering/`. It prepares
typed, auditable Shuyuan measurement results and converts them into the existing
allocation contribution-input boundary.

The current MVP formula is:

```text
measured_shuyuan_cost = base_shuyuan
                      * scenario_coefficient
                      * quality_adjustment_factor
```

`base_shuyuan` must be non-negative. `scenario_coefficient` must be positive.
The allocation contract does not impose a product-range cap; scenario governance
may define recommended ranges outside this schema. `quality_adjustment_factor`
must be positive. Compliance risk must not be used as a pricing multiplier.

The old `clinical_value_weight * model_contribution_weight * scarcity_weight`
helper behavior is retained only as deprecated Shuyuan-named helpers inside
`src/shuyuan_metering/`. It is not the current MVP Shuyuan formula and must not
regain independent implementation.

## Allocation Output Contract

`AllocationResult` is the stable output for downstream consumers:

- `participant_results`
- `total_allocated_amount`
- `diagnostics`

Reporting and future frontend code should consume this output, not allocator
internals.

Default `AllocationPipeline` results produced through `ShapleyAllocator` are
diagnosed as `legacy_prepared_utility_allocation`. They are not PRD-facing
Shapley simulation results and must not be presented as final signed contract
splits.

## Allocation Simulation Contract

`src/allocation/simulation.py` adds side-by-side simulation without changing the
stable `AllocationPipeline` path. DAUS sits upstream as the contribution-utility
scoring layer; allocation consumes DAUS or other prepared public contribution
signals and applies simulation schemes, contract constraints, role-pool ratios,
and manual-confirmation boundaries. The available simulation allocators are:

- `WeightedContributionAllocator`
- `ContractRatioAllocator`
- `ShapleySimulationAllocator`

`WeightedContributionAllocator` uses only the explicit public contribution value
already present on `ParticipantContributionInput.model_utility_score`.
`ContractRatioAllocator` uses configurable participant ratios that must be
non-negative and sum to 1. `ShapleySimulationAllocator` returns
`not_applicable` with a reason when required field-level marginal contribution
inputs are missing; it must not fabricate Shapley values.

Per PRD and DAUS design, Shapley/marginal contribution calculation belongs in
the DAUS contribution-utility layer when field/model contribution evidence is
available. The allocation-layer `ShapleySimulationAllocator` consumes prepared
marginal contribution values and must return input-insufficient /
`not_applicable` when those inputs are missing. Shapley must not fabricate
results from generic participant-level utility scores and must not be described
as the final signed contract split.

MD-DShap is an upstream DAUS strategy, not a new allocation engine. When
`algorithm_strategy = md_dshap` is selected and explicit task-level utility
evidence is available, DAUS/adapters aggregate the participant-by-task matrix
into the existing `AllocationScheme(... allocator_type="shapley",
marginal_contributions=...)` input. Allocation still only distributes the
prepared marginal contribution values; it does not build, cache, or update the
matrix.

Contract-ratio allocation is a separate simulation scheme. Final formal
allocation may include negotiation results, authorization scope, fixed service
fees, floors, caps, and manual calibration.

### Contract Constraints

The allocation simulation layer now supports explicit contract constraints:

- fixed service fees with recipient, amount, and reason;
- participant floors with minimum amount and reason;
- participant caps with maximum amount and reason;
- manual calibration with participant, amount delta, reason, and approver.

Fixed service fees are deducted before participant distribution and recorded as
separate service-fee allocation rows. Participant allocations plus service-fee
rows conserve the total pool for applicable schemes.

Floor/cap constraints are applied after the base scheme allocation. The
implementation redistributes the remaining participant pool where possible. If
the configuration cannot conserve the pool or would produce negative
allocations, the scheme returns `not_applicable` with an
`invalid_configuration` reason.

Manual calibration requires a reason and approver and records the adjustment
magnitude. Manual deltas must sum to zero across participants unless a future
phase adds an explicit funding source/sink. Invalid manual calibration returns
`not_applicable` with an `invalid_manual_adjustment` reason.

These constraints support simulation and negotiation; they are not a final
signed contract confirmation by themselves.

If `AllocationPipeline` is used for PRD-facing Shapley semantics, callers must
construct it through `AllocationPipeline.for_prd_simulation(...)` and provide
`ContributionInputBatch.constraints["shapley_input_source"] =
"field_level_model_contribution_estimate"`. Without that explicit source, the
pipeline returns input-insufficient / `not_applicable` diagnostics and no
participant allocation rows. Generic participant-level `model_utility_score`
alone is not enough to fabricate PRD-facing Shapley.

Legacy prepared-utility behavior is compatibility-only and should be requested
with `AllocationPipeline.for_legacy_prepared_utility(...)` in tests or old
callers that intentionally preserve the previous prepared-utility semantics.

Metadata remains trace context only and must never become a hidden scoring
channel.

## Local Demo API Boundary

`src/demo_api/` is a local-only wrapper for presentation linkage between
`demo_ui/` and the existing allocation simulation layer. It exposes
`POST /api/allocation/simulate` through Python standard-library HTTP handling
and does not add a new allocation engine.

The request contains scenario id, record count, selected Shuyuan items,
temporary Shuyuan unit price, and prepared participant contribution entries.
The response contains status, metrics, 30% / 40% / 30% revenue pools, simulation
schemes, diagnostics, and demo data disclosure.

The first local API version returns weighted contribution and contract-ratio
schemes when inputs are sufficient. Shapley remains `not_applicable` without
explicit field-level marginal contribution inputs. It must not fabricate
Shapley values from participant-level utility or UI state.

This local API is not a production API, deployment surface, upload parser,
database integration, authentication layer, external API client, MAR engine,
valuation engine, or production pricing engine. Frontend failure handling must
show that the backend is unavailable instead of falling back to static allocation
results.

## Artifact Contract

Reporting artifact generation preserves these MVP artifact names:

- `metrics.json`
- `run_summary.json`
- `demo_summary_report.md`
- `source_level_allocation.csv`

Shuyuan MVP reporting may also generate Shuyuan-specific reporting artifacts as
documented in `docs/reporting_contract.md`. Reporting must not generate
`mar_adjustment.csv` or any MAR artifact, and MAR logic must not be reintroduced
unless explicitly requested.
