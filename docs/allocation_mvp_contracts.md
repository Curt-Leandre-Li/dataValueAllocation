# Allocation MVP Contracts

This MVP keeps allocation boundaries explicit so the code can later grow into a
platform without turning the current workflow into a one-off demo script.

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
frontend display state, report formatting, pricing, token valuation, MAR logic,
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
- `metadata`

`ContributionInputBatch` groups these inputs with `total_amount`, metadata, and
contract-backed constraints.

Metadata is resolver context, not a scoring input. `AllocationPipeline` strips
batch and participant metadata before utility-function building and allocation
so metadata cannot act as a hidden scoring channel.

Explicit exclusions:

- no quality score or quality weight
- no raw uploaded file content
- no parsed spreadsheet rows
- no dataset-specific column names
- no frontend display state

## Future Token Weighting Contract

When token weighting is implemented later, the intended pricing-side formula is:

```text
token_cost = base_token
           * clinical_value_weight
           * model_contribution_weight
           * scarcity_weight
```

Quality assessment may become upstream governance or readiness metadata later.
It is not part of token weight assignment unless that contract is explicitly
changed.

## Allocation Output Contract

`AllocationResult` is the stable output for downstream consumers:

- `participant_results`
- `total_allocated_amount`
- `diagnostics`

Reporting and future frontend code should consume this output, not allocator
internals.

## Artifact Contract

If artifact generation exists or is added later, preserve these artifact names:

- `metrics.json`
- `run_summary.json`
- `demo_summary_report.md`
- `source_level_allocation.csv`
- `mar_adjustment.csv`

`mar_adjustment.csv` is a preserved artifact name only. Do not reintroduce MAR
logic unless explicitly requested.
