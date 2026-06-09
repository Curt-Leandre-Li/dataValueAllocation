# Agent-Facing Project Ontology

This document is a navigation aid for future Codex/Claude sessions. It captures
the current repository architecture and object boundaries so agents can choose
the right layer before editing.

It is not product authority. If this file conflicts with the authoritative PRD
or quality source, the source files under `docs/source_materials/` and the
original Chinese sources under `/Users/apple/Desktop/summerIntern` win.

## How To Use This First

Before changing code, read:

1. `AGENTS.md`
2. `docs/source_materials/README.md`
3. `docs/source_materials/shuyuan_prd_v1_authoritative_en.md`
4. `docs/source_materials/data_asset_quality_requirements_authoritative_en.md`
5. `docs/source_materials/authoritative_sources_README.md`
6. this ontology
7. the source files and tests for the target layer

Then identify exactly one phase below. Do not cross into another layer unless
the user explicitly asks for that phase and the dependency direction still
holds.

## Core Domain Concepts

| Concept | Meaning in this repo | Stable representation |
|---|---|---|
| Medical data resource | A PRD concept for registered data assets, field catalogs, authorization scope, and desensitization status. Full registration is not implemented in backend code. | Documentation and demo boundary only |
| Participant | The allocation subject. `participant_id` is the stable key; display name is presentation only. | `ParticipantContributionInput`, `AllocationParticipant` |
| Raw field | A source-side field name. It must not directly drive allocation. | Not implemented as an ingestion module |
| Standard medical field | Canonical field used for Shuyuan metering. | `StandardMedicalField` |
| Base Shuyuan mapping | Nonnegative base contribution value for a standard field, with rationale and evidence. | `BaseShuyuanMapping` |
| Scenario coefficient | Positive factor for the field in a scenario. | `ScenarioCoefficient` |
| Quality assessment | Independent seven-dimension, seventeen-indicator scoring layer. | `QualityAssessmentInput`, `QualityAssessmentResult` |
| Quality adjustment factor | Explicit handoff from quality into Shuyuan metering. It is not an allocation input field. | `QualityAdjustmentFactor` |
| Shuyuan measurement | Field-level measured contribution using the PRD formula. | `ShuyuanMeasurementInput`, `ShuyuanMeasurementResult` |
| Participant Shuyuan contribution | Participant-level aggregate of measured Shuyuan cost. | `ParticipantShuyuanContribution` |
| Prepared allocation input | Allocation-ready participant signal and pool. It does not contain uploads, quality weights, UI state, or pricing logic. | `ParticipantContributionInput`, `ContributionInputBatch` |
| Allocation result | Stable public output for downstream reporting. | `AllocationResult`, `ParticipantAllocationResult` |
| Allocation simulation result | Side-by-side scheme output for weighted contribution, contract ratio, and Shapley applicability. | `AllocationSimulationResult`, `AllocationSchemeResult` |
| Reporting bundle | Consumer-only public result bundle for local MVP reports. | `ShuyuanReportingBundle` |
| Demo UI | Static presentation surface with simulated browser-side calculations. It is not backend logic. | `demo_ui/` |

## Active Module Ontology

### Source Materials And Governance

Owner:

- `AGENTS.md`
- `docs/source_materials/`
- `docs/prd_consistency_audit_c3.md`
- `docs/prd_gap_register.md`

Purpose:

- define authority order, current gaps, and phase boundaries;
- prevent stale tests or historical phase notes from overriding PRD semantics.

Agents must not treat old summaries, untracked flow notes, generated outputs, or
demo artifacts as authoritative product requirements.

### Quality Assessment

Owner:

- `src/quality_assessment/schemas.py`
- `src/quality_assessment/scoring.py`

Produces:

- `QualityAssessmentResult`
- `QualityAdjustmentRecommendation`

Consumes:

- explicit metric scores and weights supplied by tests, fixtures, or a future
  approved assessment layer.

Must not depend on:

- allocation;
- Shuyuan metering internals;
- reporting;
- demo UI;
- real database scans or hospital integrations.

Critical invariant:

```text
dimension_score = sum(secondary_indicator_score * secondary_indicator_weight)
total_quality_score = sum(dimension_score * primary_dimension_weight)
```

The score-to-factor policy is deterministic. The `60 <= score < 70 -> 0.9`
band is an implementation assumption pending product approval, not a PRD fact.

### Shuyuan Metering

Owner:

- `src/shuyuan_metering/schemas.py`
- `src/shuyuan_metering/rules.py`
- `src/shuyuan_metering/aggregator.py`
- `src/shuyuan_metering/adapter.py`

Produces:

- `ShuyuanMeasurementResult`
- `ParticipantShuyuanContribution`
- `ContributionInputBatch` through the adapter

Consumes:

- `StandardMedicalField`
- `BaseShuyuanMapping`
- `ScenarioCoefficient`
- `QualityAdjustmentFactor`

Canonical formula:

```text
measured_shuyuan_cost = base_shuyuan * scenario_coefficient * quality_adjustment_factor
```

The adapter maps participant-level summed `measured_shuyuan_cost` into the
stable allocation field `model_utility_score`. That field name is an allocation
compatibility boundary, not a license for allocation to recompute Shuyuan.

Deprecated compatibility helpers still exist in this package for older tests and
callers. They are not the ontology foundation and must not regain independent
business meaning.

### Allocation Prepared-Input Pipeline

Owner:

- `src/allocation/contribution_inputs.py`
- `src/allocation/participant_resolver.py`
- `src/allocation/utility_function.py`
- `src/allocation/shapley_allocator.py`
- `src/allocation/allocation_pipeline.py`
- `src/allocation/allocation_result.py`

Produces:

- `AllocationResult`

Consumes:

- `ContributionInputBatch`
- `ParticipantContributionInput`

Stable path:

```text
ContributionInputBatch
  -> AllocationPipeline.run()
  -> ParticipantInputResolver
  -> ModelUtilityFunctionBuilder
  -> ShapleyAllocator
  -> AllocationResult
```

Boundary rules:

- `ParticipantInputResolver` resolves participants directly from prepared
  inputs.
- `ModelUtilityFunctionBuilder` uses only `model_utility_score`.
- Metadata is stripped before utility construction and allocation.
- Zero or negative raw contribution totals must not fall back to hidden equal
  split.
- `AllocationPipeline.for_legacy_prepared_utility(...)` is compatibility-only.
- `AllocationPipeline.for_prd_simulation(...)` requires explicit
  `constraints["shapley_input_source"] == "field_level_model_contribution_estimate"`.

PRD-facing Shapley must return input-insufficient / `not_applicable` when the
required field-level contribution inputs are missing.

### Allocation Simulation

Owner:

- `src/allocation/simulation.py`

Produces:

- `AllocationSimulationResult`
- `AllocationSchemeResult`
- `ParticipantSchemeAllocation`
- `ServiceFeeAllocation`

Consumes:

- public `ParticipantContributionInput`
- explicit scheme configuration
- optional `ContractConstraintSet`

Implemented schemes:

- `WeightedContributionAllocator`: uses `model_utility_score` only.
- `ContractRatioAllocator`: uses configured ratios that must cover all
  participants and sum to 1.
- `ShapleySimulationAllocator`: requires explicit marginal contribution inputs;
  otherwise returns `not_applicable`.

Contract constraints are simulation support, not final signed contract
confirmation. Fixed fees, floors, caps, and manual adjustments must preserve
pool conservation or return structured `not_applicable` diagnostics.

### Reporting

Owner:

- `src/reporting/artifacts.py`
- `src/reporting/schemas.py`
- `src/reporting/shuyuan_artifacts.py`

Produces:

- legacy artifact set:
  - `metrics.json`
  - `run_summary.json`
  - `source_level_allocation.csv`
  - `demo_summary_report.md`
- Shuyuan artifact set:
  - `quality_assessment_report.md`
  - `shuyuan_metering_statement.md`
  - `allocation_simulation_comparison.csv`
  - `allocation_confirmation_statement.md`
  - `compliance_audit_summary.md`
  - `assumptions.json`
  - `audit_log.jsonl`

Consumes:

- public `AllocationResult`
- public quality result object, when supplied;
- public Shuyuan measurement result objects, when supplied;
- public allocation simulation result object, when supplied;
- explicit reporting assumptions and run metadata.

Must not:

- import allocation pipeline internals, utility builders, Shapley inputs, or
  calculators;
- call `assess_quality()` or `measure_shuyuan()`;
- recompute allocation;
- fabricate missing quality, Shuyuan, or simulation results;
- generate `mar_adjustment.csv` or any MAR artifact;
- claim legal certification.

### Demo UI

Owner:

- `demo_ui/`

Purpose:

- presentation-only local React/Vite UI for stakeholder discussion.

Consumes:

- static demo data and local browser state.

Must not:

- parse uploads;
- call external APIs or backend APIs;
- persist data;
- read secrets;
- implement production pricing, valuation, MAR, BERT, LLM, database, auth, or
  deployment behavior;
- reimplement backend Shapley logic.

The UI currently contains browser-side demo calculations, including estimated
price and fixed pool splits. These are acceptable only as labeled presentation
math and must not be moved into backend contracts or described as production
pricing.

## Data Flow

Canonical backend flow:

```text
QualityAssessmentInput
  -> assess_quality()
  -> QualityAssessmentResult / QualityAdjustmentRecommendation
  -> QualityAdjustmentFactor
  -> ShuyuanMeasurementInput
  -> measure_shuyuan()
  -> ShuyuanMeasurementResult
  -> aggregate_measurement_results()
  -> ParticipantShuyuanContribution
  -> measurement_results_to_contribution_input_batch()
  -> ContributionInputBatch
  -> AllocationPipeline or AllocationSimulationRequest
  -> AllocationResult / AllocationSimulationResult
  -> ShuyuanReportingBundle
  -> reporting artifacts
```

Conceptual PRD steps not fully implemented in backend code:

```text
resource registration
  -> field catalog / data dictionary upload
  -> authorization scope registration
  -> desensitization status registration
  -> raw-field to standard-field mapping
```

Those concepts may be documented or surfaced in the demo as boundaries. They
must not be silently implemented inside allocation, reporting, or demo helpers.

## Allowed Dependencies

Backend dependency direction:

```text
quality_assessment
  -> shuyuan_metering
  -> allocation
  -> reporting
  -> demo_ui
```

Practical import rules:

- `quality_assessment` imports only its own schemas/scoring helpers.
- `shuyuan_metering` may import public allocation input contracts only in its
  adapter.
- `allocation` must not import quality, Shuyuan, reporting, ingestion, scripts,
  frontend, pricing, valuation, MAR, or deployment layers.
- `reporting` may import public `AllocationResult` for legacy artifacts and may
  accept other public results as supplied objects; it must not import calculators
  or allocation internals.
- `demo_ui` is isolated TypeScript demo code and must not become a backend
  source of truth.

## Forbidden Cross-Layer Patterns

Do not introduce:

- `quality_score`, `quality_weight`, or `qualityweight` on public allocation
  input contracts;
- metadata as a hidden scoring channel;
- source type as a scoring multiplier;
- compliance risk as a pricing multiplier;
- hidden equal split when contributions are zero, negative, or invalid;
- Shapley results from generic participant-level utility when field-level
  marginal contribution inputs are missing;
- reporting imports of allocator internals or formula functions;
- ingestion, upload parsing, database, auth, deployment, external API, BERT,
  LLM, MAR, valuation, crypto, securitization, or production pricing logic
  unless explicitly assigned in a future phase;
- frontend/backend duplication of the same business formula.

## Stable Contract Files

Treat these as stable integration boundaries:

- `src/quality_assessment/schemas.py`
- `src/quality_assessment/scoring.py`
- `src/shuyuan_metering/schemas.py`
- `src/shuyuan_metering/rules.py`
- `src/shuyuan_metering/aggregator.py`
- `src/shuyuan_metering/adapter.py`
- `src/allocation/contribution_inputs.py`
- `src/allocation/allocation_result.py`
- `src/allocation/allocation_pipeline.py`
- `src/allocation/simulation.py`
- `src/reporting/schemas.py`
- `src/reporting/artifacts.py`
- `src/reporting/shuyuan_artifacts.py`
- `docs/allocation_mvp_contracts.md`
- `docs/allocation_simulation_contract.md`
- `docs/shuyuan_metering_contract.md`
- `docs/quality_assessment_contract.md`
- `docs/reporting_contract.md`

Changing any of these requires the matching gate tests below.

## High-Risk Integration Points

- `src/allocation/allocation_pipeline.py`: default construction can look like
  Shapley, but PRD-facing Shapley requires explicit source constraints.
- `src/allocation/simulation.py`: constraint redistribution and manual
  calibration must preserve the pool or fail closed.
- `src/shuyuan_metering/adapter.py`: bridges Shuyuan to allocation through
  `model_utility_score`; do not add hidden quality fields or scoring metadata.
- `src/shuyuan_metering/rules.py`: deprecated helpers remain for compatibility;
  do not treat them as canonical formula logic.
- `src/reporting/shuyuan_artifacts.py`: accepts public result-shaped objects;
  avoid drifting into recomputation or internal allocator imports.
- `demo_ui/src/utils/calculations.ts`: contains demo presentation math only;
  do not promote it to backend policy.
- `docs/codex_refactor_plan.md`: historical phase record with stale sections;
  use it as history, not current architecture authority.
- untracked root notes such as `dausProcess.md`, `shuyuan_project_flow.md`, and
  `docs/ontology_modeling_logic.md`: useful context only when explicitly
  adopted; not active contracts.
- `outputs/`, `demo_ui/dist/`, `demo_ui/node_modules/`, `.pytest_cache/`, and
  other generated/local artifacts: not source.

## Work Phases And Gate Tests

Use the smallest relevant phase. Do not run broad builds unless the phase
requires them.

| Phase | Typical files | Gate tests |
|---|---|---|
| Authority/docs audit | `AGENTS.md`, `docs/source_materials/`, contract docs | `git diff --check`; source/boundary grep |
| Quality assessment | `src/quality_assessment/`, `docs/quality_assessment_contract.md` | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q tests/test_quality_assessment_scoring.py tests/test_quality_adjustment_factor.py` |
| Shuyuan metering | `src/shuyuan_metering/`, `docs/shuyuan_metering_contract.md` | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q tests/test_shuyuan_metering_contract.py tests/test_shuyuan_measurement_formula.py tests/test_shuyuan_metering_rules.py tests/test_shuyuan_metering_aggregation.py tests/test_shuyuan_metering_allocation_adapter.py` |
| Allocation contracts and default components | `src/allocation/contribution_inputs.py`, `participant_resolver.py`, `utility_function.py`, `allocation_pipeline.py`, `shapley_allocator.py` | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q tests/test_allocation_structure.py tests/test_allocation_contracts.py tests/test_allocation_default_components.py tests/test_shapley_allocator.py` |
| Allocation simulation and constraints | `src/allocation/simulation.py`, `docs/allocation_simulation_contract.md` | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q tests/test_weighted_contribution_allocator.py tests/test_contract_ratio_allocator.py tests/test_shapley_applicability.py tests/test_allocation_multi_scenario.py tests/test_contract_constraints.py tests/test_contribution_source_typing.py` |
| Reporting | `src/reporting/`, `docs/reporting_contract.md` | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q tests/test_reporting_artifacts.py tests/test_reporting_shuyuan_artifacts.py` |
| Demo UI presentation only | `demo_ui/`, `tests/test_demo_ui_contract.py` | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q tests/test_demo_ui_contract.py`; if UI source changes, also `npm --prefix demo_ui run test` and `npm --prefix demo_ui run build` |
| Public imports and terminology | package `__init__.py`, public docs, demo copy | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q tests/test_public_import_boundaries.py tests/test_shuyuan_import_paths.py tests/test_no_legacy_public_terms.py` |
| Ontology-only documentation | this file and adjacent docs only | `git diff --check`; no pytest required unless contract files change |

Every phase must also run:

```bash
git status --short
git diff --stat
git diff --check
```

Boundary search before final report:

```bash
grep -RInE "pricing|valuation|frontend|database|auth|deployment|MAR|mar_cap|mar_adjustment|external API|BERT|LLM" src tests docs --exclude-dir=.git --exclude-dir=.pytest_cache
```

Interpret matches in docs/tests as boundary assertions, not automatic failures.

## Agent Checklist Before Editing

1. Confirm current `git status --short`; protect user changes and untracked
   files.
2. Pick the single owning layer from this ontology.
3. Read the owning module, its contract doc, and its tests.
4. Verify the object handoff: producer, public object, consumer.
5. Refuse or defer any change that requires a forbidden dependency or hidden
   scoring channel.
6. Add or update tests only for the chosen phase.
7. Run the phase gate tests and required git checks.
8. In the final report, state whether the Shuyuan metering output can still feed
   `AllocationPipeline` through `ContributionInputBatch`.
