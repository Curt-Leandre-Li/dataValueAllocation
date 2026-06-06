# Current MVP Status

Snapshot date: 2026-06-06.

This file records the current repository state for Shuyuan refactor planning.
It is derived from the Phase 0 audit and local repository inspection.

## Working Tree

Current observed status before Phase 0.5 changes:

```text
 M .gitignore
 M AGENTS.md
 M tests/test_reporting_artifacts.py
?? demo_ui/
?? docs/codex_refactor_plan.md
?? shuyuan_prd_v1.md
?? tests/test_demo_ui_contract.py
```

Notes:

- The existing modified and untracked files predate this source-material
  normalization phase.
- Root `shuyuan_prd_v1.md` remains in place; it was copied into this directory
  rather than moved, because untracked files must not be deleted in this phase.
- Generated/local artifacts are present in the working tree, including
  `demo_ui/node_modules/`, `demo_ui/dist/`, `demo_ui/.vercel/`,
  `demo_ui/tsconfig.tsbuildinfo`, and Python `__pycache__/` directories.

## Implemented Backend Modules

```text
src/allocation/
src/token_weighting/
src/reporting/
```

Current backend path:

```text
MedicalFieldToken
  -> weight_medical_tokens()
  -> aggregate_weighted_tokens()
  -> weighted_tokens_to_contribution_input_batch()
  -> ContributionInputBatch
  -> AllocationPipeline.run()
  -> ParticipantInputResolver.resolve()
  -> ModelUtilityFunctionBuilder.build()
  -> ShapleyAllocator.allocate()
  -> AllocationResult
  -> write_allocation_artifacts()
```

## Implemented Demo UI

`demo_ui/` contains a frontend-only React + TypeScript demo using local mock
configuration and sample artifacts. It is not a production frontend and should
not be treated as backend-integrated application code.

Current demo behavior includes:

- local mock medical scenarios,
- client-side metering and presentation calculations,
- Chinese customer-facing copy,
- sample artifact previews,
- frontend contract tests,
- no backend APIs, database persistence, authentication, MAR logic, external
  service calls, real patient data, or real hospital data.

## Stable Contracts

Allocation:

- Starts from prepared `ContributionInputBatch`.
- Uses `model_utility_score` as the allocation utility signal.
- Strips metadata before utility construction and allocation.
- Must not receive `quality_score`, `quality_weight`, or hidden scoring fields
  in public allocation inputs.

Reporting:

- Consumes public `AllocationResult` only.
- Writes exactly four files:
  - `metrics.json`
  - `run_summary.json`
  - `source_level_allocation.csv`
  - `demo_summary_report.md`
- Does not generate `mar_adjustment.csv`.

Demo UI:

- Remains frontend-only.
- Uses local mock data only.
- Must not implement backend upload parsing, persistence, production pricing,
  valuation, MAR, external APIs, BERT, LLM, or real medical data processing.

## Known Refactor Drivers

- Current code and docs use Token terminology throughout backend, tests, docs,
  and demo UI.
- The Shuyuan PRD requires replacing Token terminology with Shuyuan / 数元 /
  shuyuan.
- The Shuyuan product model introduces:

```text
field_shuyuan_cost = base_shuyuan * scenario_coefficient * quality_adjustment_factor
```

- The quality adjustment factor conflicts with the current allocation contract
  unless it is modeled outside public allocation inputs or the allocation
  contract is explicitly revised.

## Source Material Gaps

- Original quality assessment source content is not locally available.
- Original UI feature source content is not locally available.
- Phase 1 implementation that depends on either missing source is blocked until
  the original material is added or a human explicitly approves the placeholder
  summary scope.
