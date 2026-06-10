# Shuyuan Refactor Plan - Phase 0 Read-Only Audit

## C3 Authority Reset Notice

C3 supersedes earlier source-material priority notes, ready-for-review notes,
test-count snapshots, and demo UI build claims in this historical plan. Earlier
validation results remain useful history only; they do not prove current PRD
consistency.

Current authority order is:

1. Original Chinese PRD under `/Users/apple/Desktop/summerIntern`.
2. Original Chinese quality source under `/Users/apple/Desktop/summerIntern`.
3. `docs/source_materials/shuyuan_prd_v1_authoritative_en.md`.
4. `docs/source_materials/data_asset_quality_requirements_authoritative_en.md`.

Current C3 status: PRD source reset complete; PRD consistency remediation in
progress. Do not open a PR yet based on historical readiness notes.

## Current Terminology Cleanup Status

`src/shuyuan_metering/` is the only Shuyuan metering package. The former
legacy compatibility package has been removed to avoid reintroducing
non-Shuyuan product terminology. Future agents must use Shuyuan / 数元 naming in
code, tests, docs, and UI copy unless quoting preserved source material.

## 1. Current Project Module Structure

Audit date: 2026-06-06.

Current working tree context:

- `.gitignore`, `AGENTS.md`, and `tests/test_reporting_artifacts.py` are already modified in the working tree.
- `demo_ui/`, `tests/test_demo_ui_contract.py`, and root `shuyuan_prd_v1.md` are untracked.
- `docs/source_materials/` now exists as the normalized source-material location.
- `docs/source_materials/shuyuan_prd_v1.md` is copied from the root local source summary and is the current Shuyuan PRD reference.
- `docs/source_materials/quality_assessment_requirements.md` and `docs/source_materials/ui_feature_requirements.md` are populated approved summaries.
- Generated/local artifacts are present under `src/**/__pycache__/`, `tests/__pycache__/`, `demo_ui/dist/`, `demo_ui/node_modules/`, `demo_ui/.vercel/`, and `demo_ui/tsconfig.tsbuildinfo`. They are not source migration targets.

First-party source structure:

```text
src/
  allocation/
    __init__.py
    allocation_pipeline.py
    allocation_result.py
    base.py
    contribution_inputs.py
    participant_resolver.py
    shapley_allocator.py
    utility_function.py
  reporting/
    __init__.py
    artifacts.py
    schemas.py
  shuyuan_metering/
    __init__.py
    adapter.py
    aggregator.py
    rules.py
    schemas.py

tests/
  test_allocation_contracts.py
  test_allocation_default_components.py
  test_allocation_structure.py
  test_demo_ui_contract.py
  test_reporting_artifacts.py
  test_shapley_allocator.py
  test_shuyuan_metering_aggregation.py
  test_shuyuan_metering_allocation_adapter.py
  test_shuyuan_metering_rules.py

docs/
  allocation_mvp_contracts.md
  reporting_contract.md
  shuyuan_metering_contract.md
  codex_refactor_plan.md
  source_materials/
    README.md
    current_mvp_status.md
    quality_assessment_requirements.md
    shuyuan_prd_v1.md
    ui_feature_requirements.md
  presentation/
    allocation_model_explanation.md
    demo_script.md
    unicom_demo_outline.md

demo_ui/
  index.html
  package.json
  package-lock.json
  README.md
  vercel.json
  sample_artifacts/
    metrics.json
    run_summary.json
    source_level_allocation.csv
    demo_summary_report.md
  src/
    App.tsx
    components/
    config/
    hooks/
    utils/
    main.tsx
    styles.css
    types.ts
```

## 2. Current MVP End-to-End Workflow and Primary Execution Path

The current backend MVP path is:

```text
MedicalFieldShuyuan
  -> weight_medical_shuyuans()
  -> aggregate_weighted_shuyuan()
  -> weighted_shuyuan_to_contribution_input_batch()
  -> ContributionInputBatch
  -> AllocationPipeline.run()
  -> ParticipantInputResolver.resolve()
  -> ModelUtilityFunctionBuilder.build()
  -> ShapleyAllocator.allocate()
  -> AllocationResult
  -> write_allocation_artifacts()
```

Important current execution details:

- `src/shuyuan_metering/` owns deterministic medical field legacy product term weighting and adapter output into allocation inputs.
- `src/allocation/` owns prepared contribution inputs, participant resolution, additive model utility, exact Shapley allocation, and stable `AllocationResult`.
- `AllocationPipeline` strips batch and participant metadata before utility construction and allocation, preventing metadata from becoming a hidden scoring channel.
- `src/reporting/` consumes only public `AllocationResult` plus explicit run metadata and writes four local artifacts.
- `demo_ui/` is a frontend-only React + TypeScript demo with local mock configuration and client-side presentation calculations. It does not call backend APIs.

## 3. Complete Inventory of Files Requiring legacy product term to Shuyuan Migration

This inventory is based on first-party searches for `legacy product term`, `legacy product term`, and `legacy product term`, excluding generated/vendor folders.

Backend source requiring semantic rename:

```text
src/shuyuan_metering/
src/shuyuan_metering/__init__.py
src/shuyuan_metering/adapter.py
src/shuyuan_metering/aggregator.py
src/shuyuan_metering/rules.py
src/shuyuan_metering/schemas.py
```

Backend identifiers requiring migration include:

- `shuyuan_metering` package and imports.
- `MedicalFieldShuyuan`.
- `ShuyuanValueFactors`.
- `WeightedMedicalShuyuan`.
- `ParticipantShuyuanContribution`.
- `shuyuan_id`.
- `shuyuan_weight`.
- `total_shuyuan_weight`.
- `shuyuan_ids` metadata key.
- `weight_medical_shuyuan()` and `weight_medical_shuyuans()`.
- `aggregate_weighted_shuyuan()`.
- `weighted_shuyuan_to_contribution_input_batch()`.

Backend tests requiring coordinated migration:

```text
tests/test_allocation_default_components.py
tests/test_shuyuan_metering_rules.py
tests/test_shuyuan_metering_aggregation.py
tests/test_shuyuan_metering_allocation_adapter.py
tests/test_reporting_artifacts.py
```

Demo UI source requiring migration:

```text
demo_ui/index.html
demo_ui/README.md
demo_ui/src/App.tsx
demo_ui/src/components/HospitalContributionChart.tsx
demo_ui/src/components/ScenarioSelector.tsx
demo_ui/src/components/TokenSelector.tsx
demo_ui/src/config/copy.ts
demo_ui/src/config/scenarios.ts
demo_ui/src/styles.css
demo_ui/src/types.ts
demo_ui/src/utils/calculations.ts
demo_ui/src/utils/calculations.test.ts
```

Demo UI identifiers and copy requiring migration include:

- `TokenSelector`.
- `TokenDefinition`.
- `tokenCost`.
- `tokenContribution`.
- `defaultRecordTokenTotal`.
- `defaultTokenUnitPrice`.
- `selectedTokenCost`.
- `totalTokens`.
- `calculateTotalTokens`.
- `sumTokenCosts`.
- `tokenUnitPrice`.
- CSS classes such as `.legacy product term-grid`, `.legacy product term-card`, `.legacy product term-copy`, `.legacy product term-cost`.
- Customer-facing Chinese copy containing `legacy product term`.

Demo UI tests requiring migration:

```text
tests/test_demo_ui_contract.py
demo_ui/src/utils/calculations.test.ts
```

Documentation and agent instructions requiring migration:

```text
AGENTS.md
docs/allocation_mvp_contracts.md
docs/shuyuan_metering_contract.md
demo_ui/README.md
shuyuan_prd_v1.md
docs/source_materials/shuyuan_prd_v1.md
docs/source_materials/current_mvp_status.md
docs/source_materials/quality_assessment_requirements.md
docs/source_materials/ui_feature_requirements.md
```

Third-party/generated references not requiring source migration:

- `demo_ui/package-lock.json` contains dependency names such as `js-tokens` and `@csstools/css-tokenizer`; these are third-party package names and should not be rewritten.
- `demo_ui/dist/` contains built output and should not be edited directly.
- `demo_ui/node_modules/` contains vendor files and should not be edited.

## 4. Existing Shared Contracts Among Allocation, Reporting, and Demo UI

Allocation input contract:

- `ParticipantContributionInput` fields are `participant_id`, `participant_display_name`, `sample_count`, `feature_count`, `model_utility_score`, and `metadata`.
- `ContributionInputBatch` contains participant inputs, `total_amount`, metadata, and constraints.
- Allocation input must not contain raw uploads, parsed spreadsheet rows, frontend state, `quality_score`, `quality_weight`, or hidden quality dimensions.

Allocation processing contract:

- `ParticipantInputResolver` resolves participants directly from prepared contribution inputs.
- `ModelUtilityFunctionBuilder` builds additive utility from `model_utility_score`.
- `ShapleyAllocator` is the current concrete allocation backend.
- Raw contribution totals less than or equal to zero produce zero normalized shares and no hidden equal-split fallback.

Allocation output contract:

- `AllocationResult` is the stable output for downstream consumers.
- Reporting and future UI code should consume stable outputs, not allocator internals.

Reporting contract:

- Reporting consumes only `AllocationResult` plus explicit run metadata.
- Reporting writes exactly:
  - `metrics.json`
  - `run_summary.json`
  - `source_level_allocation.csv`
  - `demo_summary_report.md`
- Reporting does not generate `mar_adjustment.csv`.
- Reporting must not import legacy product term weighting, ingestion, pricing, valuation, database, auth, deployment, external APIs, BERT, LLM, MAR, allocation internals, or utility-builder internals.

Demo UI contract:

- `demo_ui/` is presentation-only and frontend-only.
- It uses local mock configuration and sample artifacts.
- It does not call backend APIs, persist data, parse uploads, implement production pricing, run valuation, perform MAR logic, or use real hospital/patient/transaction data.
- Existing UI tests assert no external network dependencies, no bundled secret/env references, no `quality_score` or `quality_weight`, and no Shapley reimplementation in JavaScript.

## 5. Mandatory Changes Required by the New Shuyuan PRD

Terminology changes:

- Replace project terminology from legacy product terminology to Shuyuan/数元/shuyuan.
- Define Shuyuan as a standardized measurement unit for value contribution of medical data fields.
- Clearly state Shuyuan is not a blockchain legacy product term, cryptocurrency, security, proof of data ownership, or LLM text legacy product term.

Conceptual model changes:

- Replace the current legacy product term-weighting framing with Shuyuan metering.
- Introduce the PRD formula:

```text
field_shuyuan_cost = base_shuyuan * scenario_coefficient * quality_adjustment_factor
```

- Map current deterministic weighting concepts into an auditable Shuyuan factor model instead of preserving legacy product term-specific names.
- Keep the calculation deterministic and explainable.

Product scope changes:

- The Shuyuan MVP should support standard field mapping, base Shuyuan mapping, scenario coefficient loading, quality assessment inputs, contribution/revenue allocation simulation, reports, and multi-scenario comparison.
- The current project has Shapley allocation and reporting, but does not yet have a quality assessment module, field mapping module, base Shuyuan library, scenario coefficient matrix, or multi-scenario comparison output.

Contract conflict requiring decision:

- Current AGENTS and tests explicitly prevent `quality_score` and `quality_weight` from entering public allocation inputs.
- The PRD requires a quality adjustment factor in the Shuyuan formula.
- The next phase must decide whether quality adjustment is applied before allocation as part of Shuyuan contribution signal preparation, or remains display/readiness metadata until the allocation contract is explicitly updated.

## 6. Quality Assessment Module Requirements

The quality assessment source summary identifies 7 primary quality dimensions and 17 secondary indicators.

Primary dimensions:

1. 规范性
2. 准确性
3. 完整性
4. 唯一性
5. 一致性
6. 时效性
7. 可访问性

Secondary indicators:

1. 命名规范性
2. 数据长度规范性
3. 数据精度规范性
4. 数据格式规范性
5. 元数据规范性
6. 参考数据规范性
7. 数据模型规范性
8. 数据范围准确性
9. 编码/代码准确性
10. 数据元素完整性
11. 数据记录完整性
12. 数据唯一标识程度
13. 数据冗余性
14. 相同数据一致性
15. 关联数据一致性
16. 数据记录及时性
17. 数据字段可访问性

Required future module behavior:

- Keep quality assessment deterministic, auditable, and source-backed.
- Separate quality assessment from allocation internals.
- Do not hide quality logic inside metadata.
- Do not add `quality_score`, `quality_weight`, or `qualityweight` to public allocation inputs unless the allocation contract is explicitly changed.
- If the Shuyuan formula uses a quality adjustment factor, expose it as a typed Shuyuan preparation output, not as an implicit allocation-side fallback.
- Support both system-tool assessment and human/expert review as explicit, traceable inputs if later implemented.

## 7. Required UI Additions

The Shuyuan UI requirements imply four additions to the current `demo_ui/` presentation surface.

Shuyuan concept explanation module:

- Explain 数元 as a medical data field value-contribution measurement unit.
- Include the explicit negative definition: not blockchain legacy product term, cryptocurrency, security, ownership proof, or LLM text legacy product term.
- Replace customer-facing legacy product wording with 数元.
- Keep any technical identifiers in appendix/preview sections only.

Factor weight library:

- Show base Shuyuan, scenario coefficient, quality adjustment factor, scarcity, clinical value, and model contribution factors as a coherent library.
- Avoid duplicating factor constants across components.
- Use one configuration source for field factors and scenario factors.

Scenario heatmap visualization:

- Show how a field/Shuyuan changes by scenario.
- Use clear Chinese business labels and readable visual encodings.
- Do not infer real market validity from mock values.

Multi-scenario comparison module:

- Compare at least the configured medical scenarios side by side.
- Show Shuyuan totals, estimated values if allowed by current scope, revenue pool splits, and contribution outcomes.
- Avoid adding backend API calls or persistence.
- Keep all data mock/demo unless real data governance is approved.

## 8. Recommended Phased Refactor Roadmap

### C3 PRD Consistency Remediation

C3 work is governed by the authoritative PRD and quality source, not by old repo
summaries or historical phase notes. P1 evolution items such as real model
contribution integration, dynamic coefficient/pricing optimization, Nucleolus,
and automated compliance checks are roadmap items, not C3 MVP blockers.

C3a - docs/instruction truth reset:

- Generate authoritative working markdown from the original Chinese sources if
  missing.
- Update AGENTS.md, source-material README, current status, contract docs,
  presentation docs, and the PRD gap register.
- Mark old source summaries as superseded.

C3b - Shapley and allocation semantics:

- Treat Shapley as conditional allocation simulation.
- Require field-level model contribution estimates.
- Return input-insufficient / not_applicable when inputs are missing.
- Do not describe Shapley as an unconditional final signed contract split.

C3c - contribution source typing and contract constraints:

- Normalize source typing for measured_data, expert_estimate, and
  contract_agreement.
- Add or document fixed service fees, floors, caps, and manual calibration with
  reason, adjustment magnitude, and approver.

C3d - quality factor mapping disclosure:

- Keep seven primary indicators and seventeen secondary indicators aligned with
  the quality source.
- Mark 60 <= score < 70 -> 0.9 as an implementation assumption pending product
  approval unless product explicitly approves it.
- Keep compliance risk out of quality-factor multiplication.

C3e - PRD-formal reporting alignment:

- Align reporting docs and outputs with PRD report titles and required quality
  report fields.
- Cover full-process audit event types: data upload, mapping modification, rule
  configuration, calculation run, and report export.
- Do not claim legal certification in compliance summaries.

C3f - demo UI validation / commit decision:

- `demo_ui` source exists as untracked files in the current worktree.
- Do not claim npm build passed in C3 unless it is actually run in this
  worktree and reported in the current phase result.
- Decide whether to commit, validate, or truthfully remove demo UI claims in a
  dedicated phase.

Phase 0 - read-only audit and plan:

- Add only `docs/codex_refactor_plan.md`.
- Do not modify business code, tests, UI code, or run builds/tests.

Phase 0.7 - permanent safety and architecture gates:

- Add the permanent review protocol to `AGENTS.md`.
- Record in this plan that every future phase must follow the AGENTS.md safety, logic-correctness, architecture, validation, and final-report gates before it can be reported complete.
- Do not modify product implementation, tests, demo UI logic, package files, lock files, or generated artifacts.

Phase 1 - source and contract alignment:

- Phase 1a terminology migration is unblocked by the populated source-material summaries.
- Update `AGENTS.md` and contract docs from Shuyuan MVP to Shuyuan MVP.
- Resolve the quality-adjustment contract conflict before code changes.
- Treat quality assessment implementation as dependent on `docs/source_materials/quality_assessment_requirements.md`.
- Treat demo UI enhancement as dependent on `docs/source_materials/ui_feature_requirements.md`.

Phase 1a - public terminology migration completed:

- Migrated public-facing docs and demo UI copy from Legacy product terminology to 数元 / Shuyuan terminology.
- Updated demo UI helper/domain names in-place from legacy product wording to Shuyuan wording without moving untracked files or changing UI structure.
- Added `tests/test_no_legacy_public_terms.py` to scan public docs and demo UI content for exposed legacy product terminology.
- Remaining legacy terminology is intentionally allowlisted in `docs/source_materials/`, this migration plan, `AGENTS.md` guardrails, backend/internal tests, and legacy implementation paths.
- `src/shuyuan_metering/` is not renamed in Phase 1a because backend package migration is reserved for Phase 1b or a later explicit module-rename phase; Phase 1a changes public terminology only.
- `shuyuan_project_flow.md` was not treated as authoritative source material, was not included in terminology enforcement, and was not modified, moved, or deleted.
- The exact command `PYTHONDONTWRITEBYTECODE=1 pytest -p no:cacheprovider tests/test_no_legacy_public_terms.py` could not run because the `pytest` executable is not on PATH (`zsh: command not found: pytest`). The equivalent module command `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -p no:cacheprovider tests/test_no_legacy_public_terms.py` ran successfully.

Phase 1b - backend Shuyuan contract naming migration completed:

- Added canonical backend package `src/shuyuan_metering/`.
- Renamed canonical contract names to `MedicalFieldShuyuan`, `ShuyuanValueFactors`, `WeightedMedicalShuyuan`, and `ParticipantShuyuanContribution`.
- Preserved the existing deterministic weighting semantics:

```text
shuyuan_weight = clinical_value_weight * model_contribution_weight * scarcity_weight
```

- Kept `src/shuyuan_metering/` as a small deprecated compatibility shim that delegates to `src/shuyuan_metering/`; it must not regain independent implementation logic.
- Updated canonical tests to import `shuyuan_metering`; legacy legacy product term-weighting tests remain only as compatibility-shim coverage and emit `DeprecationWarning`.
- Updated `docs/shuyuan_metering_contract.md` as the canonical contract and retained `docs/shuyuan_metering_contract.md` only as a deprecated pointer.
- Did not implement `base_shuyuan * scenario_coefficient * quality_adjustment_factor`.
- Did not change allocation behavior, reporting behavior, demo UI structure, package files, lock files, source materials, root `shuyuan_prd_v1.md`, or `shuyuan_project_flow.md`.

Phase 2 - Shuyuan three-layer formula implementation completed:

- Implemented the Shuyuan product formula in the canonical
  `src/shuyuan_metering/` package:

```text
measured_shuyuan_cost = base_shuyuan * scenario_coefficient * quality_adjustment_factor
```

- Added Phase 2 public contracts: `StandardMedicalField`,
  `BaseShuyuanMapping`, `ScenarioCoefficient`, `QualityAdjustmentFactor`,
  `ShuyuanMeasurementInput`, and `ShuyuanMeasurementResult`.
- Added canonical formula/adapter functions: `measure_shuyuan()`,
  `measure_shuyuan_batch()`, `aggregate_measurement_results()`, and
  `measurement_results_to_contribution_input_batch()`.
- Used `Decimal` for metering calculations and did not introduce implicit
  rounding or quantization.
- Added validation for nonnegative `base_shuyuan`, positive
  `scenario_coefficient`, positive `quality_adjustment_factor`, quality score
  bounds, field-code consistency, explicit assumptions/source/evidence fields,
  and invalid decimal inputs.
- Rejected compliance-risk multiplier policy codes in the quality adjustment
  contract.
- Kept one canonical Phase 2 implementation source of truth in
  `src/shuyuan_metering/`.
- Kept `src/shuyuan_metering/` as a deprecated compatibility shim delegating to
  `src/shuyuan_metering/`.
- Retained old clinical/model/scarcity helpers only as deprecated
  compatibility helpers; they are not the canonical MVP formula.
- Preserved the allocation algorithm. The adapter maps summed
  `measured_shuyuan_cost` into the existing `model_utility_score` input field
  and keeps metadata trace-only.
- Did not implement `src/quality_assessment/`; Phase 2 only consumes an
  explicit `QualityAdjustmentFactor`.
- Did not modify reporting computation behavior, demo UI files, package files,
  lock files, source materials, root `shuyuan_prd_v1.md`, or
  `shuyuan_project_flow.md`.
- Phase 2 changed files:
  - `src/shuyuan_metering/__init__.py`
  - `src/shuyuan_metering/adapter.py`
  - `src/shuyuan_metering/aggregator.py`
  - `src/shuyuan_metering/rules.py`
  - `src/shuyuan_metering/schemas.py`
  - `src/shuyuan_metering/__init__.py`
  - `src/shuyuan_metering/adapter.py`
  - `src/shuyuan_metering/aggregator.py`
  - `src/shuyuan_metering/rules.py`
  - `src/shuyuan_metering/schemas.py`
  - `tests/test_shuyuan_metering_contract.py`
  - `tests/test_shuyuan_measurement_formula.py`
  - `tests/test_shuyuan_metering_rules.py`
  - `tests/test_shuyuan_metering_aggregation.py`
  - `tests/test_shuyuan_metering_allocation_adapter.py`
  - `tests/test_shuyuan_metering_rules.py`
  - `tests/test_shuyuan_metering_aggregation.py`
  - `tests/test_shuyuan_metering_allocation_adapter.py`
  - `docs/shuyuan_metering_contract.md`
  - `docs/codex_refactor_plan.md`
- Phase 2 validation status:
  - `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -p no:cacheprovider tests/test_shuyuan_metering_contract.py tests/test_shuyuan_measurement_formula.py`
    passed with 20 tests.
  - `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -p no:cacheprovider tests/test_shuyuan_metering_rules.py tests/test_shuyuan_metering_aggregation.py tests/test_shuyuan_metering_allocation_adapter.py tests/test_shuyuan_metering_rules.py tests/test_shuyuan_metering_aggregation.py tests/test_shuyuan_metering_allocation_adapter.py`
    passed with 14 tests.
  - `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -p no:cacheprovider tests/test_no_legacy_public_terms.py`
    passed with 1 test.
  - `python3 -m compileall src` passed.
  - `git diff --check` had no output.
- Residual risks:
  - Deprecated compatibility helpers remain until a cleanup phase removes legacy
    callers.
  - Full seven-dimension quality assessment is still Phase 3.
  - Allocation still receives the measured contribution through the stable
    `model_utility_score` field; a future contract revision could add a more
    domain-specific allocation input name if approved.

Phase 2.5a - import path normalization completed:

- Import policy:
  - `src/shuyuan_metering/` uses package-relative imports internally.
  - The canonical public package is available as `src.shuyuan_metering` from
    the repository root.
  - The same public package is available as `shuyuan_metering` when `src/` is
    on `sys.path`.
  - `src/shuyuan_metering/adapter.py` contains a narrow import-path fallback
    for the existing top-level `allocation` package contract when imported via
    the repository-root namespace path.
- Both `import src.shuyuan_metering` and `import shuyuan_metering` with `src/`
  on `sys.path` are supported and expose the frozen Phase 2 exports:
  `StandardMedicalField`, `BaseShuyuanMapping`, `ScenarioCoefficient`,
  `QualityAdjustmentFactor`, `ShuyuanMeasurementInput`,
  `ShuyuanMeasurementResult`, `measure_shuyuan_batch`,
  `aggregate_measurement_results`, and
  `measurement_results_to_contribution_input_batch`.
- `src/shuyuan_metering/` remains a deprecated compatibility shim. It supports
  `import shuyuan_metering` with `src/` on `sys.path` and
  `import src.shuyuan_metering` from the repository root, and it still delegates
  to `src/shuyuan_metering/` without copying implementation logic.
- No Shuyuan formula semantics, allocation behavior, reporting behavior, demo
  UI files, package files, lock files, source materials, root
  `shuyuan_prd_v1.md`, or `shuyuan_project_flow.md` were changed.
- Phase 2.5a validation uses no-artifact syntax compilation, not
  `python3 -m compileall`, and future phase validation should prefer the same
  no-artifact syntax check unless a phase explicitly allows compileall.
- Phase 2.5 should be rerun after this import-path normalization to freeze the
  public interface before opening Parallel Window A.

Phase 2.5 - Shuyuan metering interface freeze completed:

- Frozen public `shuyuan_metering` exports:
  - `StandardMedicalField`
  - `BaseShuyuanMapping`
  - `ScenarioCoefficient`
  - `QualityAdjustmentFactor`
  - `ShuyuanMeasurementInput`
  - `ShuyuanMeasurementResult`
  - `measure_shuyuan_batch`
  - `aggregate_measurement_results`
  - `measurement_results_to_contribution_input_batch`
- Supported import modes:
  - `import src.shuyuan_metering` from the repository root.
  - `import shuyuan_metering` when `src/` is on `sys.path`.
- Deprecated `shuyuan_metering` shim import status:
  - `import src.shuyuan_metering` works from the repository root.
  - `import shuyuan_metering` works when `src/` is on `sys.path`.
  - The shim remains deprecated and delegates to `shuyuan_metering`; it must
    not regain independent business logic.
- Phase 3 may consume:
  - `QualityAdjustmentFactor` as the explicit quality-factor handoff contract.
  - `StandardMedicalField` for field-code/display/category alignment.
  - `ShuyuanMeasurementInput` only as a downstream integration target after
    quality assessment has produced explicit, audited quality-factor values.
- Phase 4 may consume:
  - `ShuyuanMeasurementResult` as the public measured field result.
  - `aggregate_measurement_results()` for participant-level measured Shuyuan
    totals.
  - `measurement_results_to_contribution_input_batch()` for the existing
    allocation adapter boundary.
- Adapter boundary into allocation:
  - The adapter maps summed `measured_shuyuan_cost` into the stable
    `ParticipantContributionInput.model_utility_score` field.
  - Adapter metadata remains trace context only and must not become a hidden
    scoring channel.
  - Allocation algorithms remain outside the Shuyuan metering package.
- The old clinical/model/scarcity formula remains only in deprecated
  compatibility helpers and historical docs; it is not the canonical MVP
  formula.
- Later phase validation should use no-artifact syntax validation instead of
  `python3 -m compileall` unless a phase explicitly allows compileall.
- Adapter import fallback assessment:
  - The fallback exists because `src/allocation/__init__.py` still uses
    top-level `allocation.*` imports while Phase 2.5 requires
    `import src.shuyuan_metering` from the repository root.
  - The fallback catches only `ModuleNotFoundError` for the missing
    `allocation` package path, adds the local `src/` directory to `sys.path`,
    and retries the same allocation contract import.
  - It does not catch business errors, formula errors, adapter conversion
    errors, validation errors, or allocation execution errors.
  - It should be revisited in a later import-normalization cleanup phase if
    allocation package imports are normalized to support both namespace and
    top-level import modes.
- Phase 2.5 validation status:
  - Public exports exist under both supported `shuyuan_metering` import modes.
  - Deprecated `shuyuan_metering` shim imports work in both supported modes.
  - Targeted tests passed with 39 tests.
  - No-artifact syntax validation passed for 21 Python files.
  - `git diff --check` had no output.
- Parallel Window A is safe to open for Phase 3 and Phase 4 after this freeze
  gate, provided each parallel task follows `AGENTS.md` and has a strict file
  whitelist.

Phase 3 - quality assessment module:

- Add a small `src/quality_assessment/` module only after the Shuyuan contribution contract is settled.
- Use `docs/source_materials/quality_assessment_requirements.md` as the quality dimensions and scoring source.
- Represent 7 primary dimensions and 17 secondary indicators as typed, deterministic structures.
- Keep quality outputs explicit and auditable.

Phase 4 - allocation multi-simulation:

- Add a bounded allocation simulation layer after the Shuyuan metering
  interface freeze.
- Support weighted-contribution, contract-ratio, and conditional Shapley
  simulation outputs side by side.
- Preserve the existing allocation pipeline, reporting behavior, demo UI, and
  source materials.

Phase 5 - demo UI Shuyuan feature update:

- Convert customer-facing copy and TypeScript domain types from legacy product term to Shuyuan.
- Use `docs/source_materials/ui_feature_requirements.md` as the demo UI feature source.
- Add Shuyuan concept explanation, factor weight library, scenario heatmap, and multi-scenario comparison.
- Keep the UI frontend-only, mock-data-only, and free of backend APIs or persistence.

Phase 6 - cleanup and acceptance:

- Remove temporary compatibility wrappers only after all callers have migrated.
- Run full backend and frontend validation.
- Run final source scans to prove no first-party Legacy product terminology remains except historical references explicitly allowed in source-material documents.

## 9. Allowed File Modification Scope for Each Phase

Phase 0:

```text
docs/codex_refactor_plan.md
```

Phase 0.7:

```text
AGENTS.md
docs/codex_refactor_plan.md
```

Phase 1:

```text
AGENTS.md
docs/source_materials/
docs/allocation_mvp_contracts.md
docs/reporting_contract.md
docs/shuyuan_metering_contract.md or replacement Shuyuan contract doc
docs/presentation/*.md
```

Phase 1b:

```text
src/shuyuan_metering/
src/shuyuan_metering/
tests/test_shuyuan_metering*.py
tests/test_shuyuan_metering*.py
tests/test_allocation_default_components.py
tests/test_reporting_artifacts.py
docs/shuyuan_metering_contract.md
docs/shuyuan_metering_contract.md
docs/codex_refactor_plan.md
```

Phase 2:

```text
src/shuyuan_metering/
src/shuyuan_metering/ only for temporary compatibility updates
tests/test_shuyuan*.py
tests/test_allocation_default_components.py
tests/test_reporting_artifacts.py
docs/*shuyuan*.md
```

Phase 3:

```text
src/quality_assessment/
tests/test_quality_assessment*.py
docs/quality_assessment*.md
```

Phase 4:

```text
src/allocation/
tests/test_allocation_multi_scenario.py
tests/test_contract_ratio_allocator.py
tests/test_weighted_contribution_allocator.py
tests/test_shapley_applicability.py
docs/allocation_simulation_contract.md
```

Phase 5:

```text
demo_ui/
tests/test_demo_ui_contract.py
```

Phase 6:

```text
src/
tests/
docs/
demo_ui/
AGENTS.md
```

Phase 6 should be limited to cleanup, contract consistency, generated-artifact exclusion, and acceptance fixes.

## 10. Validation and Acceptance Commands for Each Phase

Phase 0:

```bash
git status --short
git diff --stat
find src tests docs demo_ui -maxdepth 3 -type f | sort
grep -RInE "legacy product term|legacy product term|legacy product term" src tests docs demo_ui AGENTS.md shuyuan_prd_v1.md --exclude-dir=.git --exclude-dir=.pytest_cache --exclude-dir=__pycache__ --exclude-dir=node_modules --exclude-dir=dist --exclude-dir=.vercel
find docs/source_materials -maxdepth 2 -type f | sort
git diff --check
```

Phase 0.7:

```bash
git status --short
git diff --stat
git diff --check
grep -n "Permanent Safety and Architecture Review Protocol" AGENTS.md
grep -n "Phase 0.7" docs/codex_refactor_plan.md
```

Phase 1:

```bash
git diff --check
grep -RInE "legacy product term|legacy product term|legacy product term" AGENTS.md docs --exclude-dir=.git --exclude-dir=.pytest_cache
```

Phase 1b:

```bash
git diff -- demo_ui/src/utils/calculations.ts demo_ui/src/utils/calculations.test.ts
find src/shuyuan_metering -maxdepth 3 -type f | sort || true
find src/shuyuan_metering -maxdepth 3 -type f | sort
grep -RInE "MedicalFieldShuyuan|ShuyuanValueFactors|WeightedMedicalShuyuan|ParticipantShuyuanContribution|shuyuan_metering|legacy product term" src tests docs --exclude-dir=node_modules --exclude-dir=dist --exclude-dir=build --exclude='*.lock' || true
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -p no:cacheprovider tests/test_no_legacy_public_terms.py
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -p no:cacheprovider tests/test_*shuyuan* tests/test_*legacy product term* 2>/dev/null || true
python3 -m compileall src
git status --short --untracked-files=all
git diff --stat
git diff --check
```

Phase 2:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_shuyuan*.py tests/test_allocation_default_components.py tests/test_reporting_artifacts.py -q
git diff --check
grep -RInE "from .*shuyuan_metering|import .*shuyuan_metering|MedicalFieldShuyuan|ShuyuanValueFactors|WeightedMedicalShuyuan|ParticipantShuyuanContribution|shuyuan_weight|shuyuan_id" src tests docs --exclude-dir=.git --exclude-dir=.pytest_cache --exclude-dir=__pycache__
```

Phase 3:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_quality_assessment*.py -q
git diff --check
grep -RInE "quality_score|quality_weight|qualityweight" src tests docs --exclude-dir=.git --exclude-dir=.pytest_cache --exclude-dir=__pycache__
```

Phase 4:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_allocation_multi_scenario.py tests/test_contract_ratio_allocator.py tests/test_weighted_contribution_allocator.py tests/test_shapley_applicability.py -q
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_allocation_default_components.py -q
git diff --check
grep -RInE "metadata|quality_score|quality_weight|equal split|均分|30/40/30|3:4:3|hardcoded" src/allocation tests docs/allocation_simulation_contract.md --exclude-dir=.git --exclude-dir=.pytest_cache --exclude-dir=__pycache__
```

Phase 5:

```bash
cd demo_ui && npm test -- --run
cd demo_ui && npm run build
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_demo_ui_contract.py -q
git diff --check
grep -RInE "legacy product term|legacy product term|legacy product term|quality_score|quality_weight|mar_adjustment|backend API|database|auth|BERT|LLM" demo_ui tests/test_demo_ui_contract.py --exclude-dir=node_modules --exclude-dir=dist --exclude-dir=.vercel
```

Phase 6:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q
cd demo_ui && npm test -- --run
cd demo_ui && npm run build
git diff --check
grep -RInE "legacy product term|legacy product term|legacy product term" src tests docs demo_ui AGENTS.md --exclude-dir=.git --exclude-dir=.pytest_cache --exclude-dir=__pycache__ --exclude-dir=node_modules --exclude-dir=dist --exclude-dir=.vercel
```

Phase 5 and Phase 6 commands intentionally include builds, but those commands are not allowed during Phase 0.
All future phases must also follow the permanent safety, logic-correctness, architecture, validation, stop-condition, and final-report gates defined in `AGENTS.md`.

## 11. Architectural Constraints to Prevent Technical Debt and Duplicated Logic

- Do not perform a blind repository-wide string replacement; migrate identifiers by module boundary.
- Keep one source of truth for Shuyuan factors, scenario coefficients, and quality adjustment rules.
- Do not maintain parallel Shuyuan and legacy terminology implementations.
- If temporary compatibility aliases are approved, they must be thin import wrappers and must be removed in the cleanup phase.
- Do not put scoring logic in metadata.
- Do not add `quality_score`, `quality_weight`, or `qualityweight` to public allocation inputs without explicit contract approval.
- Do not modify allocation algorithms for naming migration.
- Do not introduce new allocation engines unless a phase explicitly supersedes
  the prior restriction. Phase 4 approved bounded simulation allocators while
  preserving the existing allocation pipeline.
- Reporting must continue to consume public output contracts only.
- Demo UI must remain frontend-only unless a later phase explicitly changes scope.
- Do not add backend APIs, database persistence, auth, deployment automation, external APIs, BERT, LLM, MAR, blockchain, crypto, securities, or real medical data processing.
- Do not edit generated outputs such as `demo_ui/dist/`, `demo_ui/node_modules/`, `.vercel/`, `__pycache__/`, or `tsconfig.tsbuildinfo`.
- Keep tests focused on contracts and boundary behavior; do not weaken existing boundary tests to make migration easier.

## 12. Open Questions, Uncertainties, and Decisions Requiring Human Confirmation

1. The required source-material directory now exists and the quality/UI files are populated approved summaries. Should future work continue to treat these summaries as authoritative, or will original source files be added later for stricter traceability?
2. Should the backend package be renamed from `src/shuyuan_metering/` to `src/shuyuan_weighting/`, or should a broader term such as `src/shuyuan/` own field mapping, factor weighting, and quality adjustment?
3. Should public Python identifiers be immediately breaking-renamed, or should one temporary compatibility layer preserve old imports for one phase?
4. The PRD requires a quality adjustment factor, while current allocation contracts forbid quality fields in allocation inputs. Should quality adjustment affect Shuyuan contribution signals before allocation, or remain display/readiness metadata for now?
5. The PRD mentions dynamic pricing and value calculation, while current AGENTS forbids pricing, valuation, and production money calculation except existing demo presentation math. What exact pricing scope is approved for the Shuyuan MVP?
6. Resolved in Phase 4: multi-scenario comparison uses bounded simulation
   allocators and leaves the existing allocation pipeline intact.
7. Should existing artifact filenames remain English and stable (`metrics.json`, `run_summary.json`, `source_level_allocation.csv`, `demo_summary_report.md`) after Shuyuan migration?
8. Should demo UI legacy product term IDs such as `ONC_GENE` become Shuyuan IDs, or should they remain as medical field codes with separate Shuyuan display labels?
9. Should real stakeholder names such as China Unicom and Beijing medical model company appear in demo copy, or remain generalized to avoid customer/private-data assumptions?
10. Should generated and local artifacts currently present in the tree be cleaned in a separate housekeeping phase?
11. What is the canonical English spelling for code identifiers: `shuyuan`, `Shuyuan`, or a more descriptive term such as `DataValueUnit`?
12. Should historical source documents retain the word `legacy product term` when explaining why it was replaced, or should all first-party docs eliminate it except direct quoted/source-material context?

## 13. Parallel Window A - Phase 3 and Phase 4 Status

Execution pattern:

- Pattern C was used because Phase 0 through Phase 2.5 changes are still
  uncommitted and isolated worktrees would not automatically include the
  current baseline.
- No subagents were launched. Phase 3 and Phase 4 were run sequentially in the
  current working tree.

Phase 3 quality assessment:

- Added `src/quality_assessment/` as an independent module.
- Public contracts:
  - `QualityDimension`
  - `QualitySubIndicator`
  - `QualityMetricScore`
  - `QualityDimensionScore`
  - `QualityAssessmentInput`
  - `QualityAssessmentResult`
  - `QualityIssue`
  - `QualityAdjustmentPolicy`
  - `QualityAdjustmentRecommendation`
  - `assess_quality()`
- The module implements the seven primary dimensions and seventeen secondary
  indicators from `docs/source_materials/quality_assessment_requirements.md`.
- Scoring uses a two-level `Decimal` weighted average and validates score
  bounds, primary-weight normalization, and secondary-weight normalization.
- The quality adjustment policy is deterministic:
  - total score >= 90 -> factor 1.1
  - total score >= 70 -> factor 1.0
  - total score >= 60 -> factor 0.9
  - total score < 60 -> factor 0.8
- Source types are limited to `rule_check`, `expert_estimate`, and
  `demo_fixture`.
- The module does not import allocation and does not require real database or
  real hospital data.
- Compliance risk is rejected as a pricing multiplier.
- Phase-local validation:
  - The quality assessment targeted pytest command passed with 17 tests.
  - No-artifact syntax validation passed for 3 quality assessment Python files.

Phase 4 allocation multi-simulation:

- Added `src/allocation/simulation.py` without changing the existing
  `AllocationPipeline` or Shapley backend behavior.
- Public contracts:
  - `ParticipantSchemeAllocation`
  - `AllocationScheme`
  - `AllocationSchemeResult`
  - `AllocationSimulationRequest`
  - `AllocationSimulationResult`
  - `WeightedContributionAllocator`
  - `ContractRatioAllocator`
  - `ShapleySimulationAllocator`
  - `run_allocation_simulation()`
- `WeightedContributionAllocator` uses only explicit public contribution values
  from `ParticipantContributionInput.model_utility_score`.
- `ContractRatioAllocator` uses configurable participant ratios, validates
  non-negative ratios, and requires ratios to sum to 1.
- `ShapleySimulationAllocator` returns `not_applicable` when field-level
  marginal contribution inputs are missing and does not fabricate Shapley
  values.
- Applicable simulation schemes conserve the distributable pool; metadata
  remains trace context and is not used as a hidden scoring channel.
- Phase-local validation:
  - The allocation simulation targeted pytest command passed with 11 tests.
  - `tests/test_allocation_default_components.py` passed with 5 tests and only
    expected deprecation warnings from the legacy compatibility shim.
  - No-artifact syntax validation passed for 9 allocation Python files.

Merge Gate A status:

- Phase 3 and Phase 4 coexist through public contracts only.
- `quality_assessment` remains upstream and independent.
- `allocation` does not import `quality_assessment`.
- `shuyuan_metering` remains the frozen Phase 2.5 boundary for measured
  Shuyuan contribution outputs.
- No reporting behavior, demo UI files, source materials, package files, lock
  files, root duplicate source files, or `shuyuan_project_flow.md` were changed.
- The final Merge Gate A validation commands passed in the orchestration
  handoff. Phase 5 reporting may start next, but it was not started from
  Parallel Window A.

## 14. Phase 5 Reporting Artifacts Status

Phase 5 upgraded reporting for the Shuyuan MVP while preserving the existing
allocation artifact contract.

Changed reporting surface:

- Added public reporting contracts:
  - `ReportingArtifact`
  - `ReportingArtifactManifest`
  - `ReportAssumption`
  - `AuditLogEntry`
  - `ReportingRunInput`
  - `ShuyuanReportingBundle`
- Added `write_shuyuan_reporting_artifacts()` as the Shuyuan MVP reporting
  entry point.
- Kept `write_allocation_artifacts()` and the four legacy MVP artifact names.

Artifacts generated by the Shuyuan reporting bundle:

- `metrics.json`
- `run_summary.json`
- `source_level_allocation.csv`
- `demo_summary_report.md`
- `quality_assessment_report.md`
- `shuyuan_metering_statement.md`
- `allocation_simulation_comparison.csv`
- `allocation_confirmation_statement.md`
- `compliance_audit_summary.md`
- `assumptions.json`
- `audit_log.jsonl`

Boundary confirmations:

- Reporting consumes supplied public result objects only.
- Reporting does not recompute allocation, quality scoring, or the Shuyuan
  metering formula.
- Reporting does not import allocator internals, allocation pipelines, utility
  builders, ingestion internals, demo UI code, package files, or source
  materials.
- `compliance_audit_summary.md` is explicitly not a legal certification.
- The generated reports disclose assumptions and simulated/demo data status.
- No report artifacts are written to the repository root by tests; tests use
  `tmp_path`.

Phase 5 validation status:

- Reporting targeted tests passed with 18 tests and expected deprecated shim
  warnings from the pre-existing full MVP path smoke test.
- Targeted Phase 2/3/4 regression tests passed.
- No-artifact syntax validation passed for reporting Python files.
- `git diff --check` had no output.

Phase 6 demo UI may start after Phase 5. Do not start it automatically from
Phase 5.

## 15. Phase 6 Demo UI Shuyuan Enhancement Status

Phase 6 upgraded the presentation-only `demo_ui/` into a Shuyuan MVP
demonstration interface for Chinese business stakeholders.

UI modules added:

- `数元说文解字`
- `高质量医疗数元因子权重库`
- `数元场景热度图谱`
- `多方案收益分配对比`

Changed demo UI surface:

- Renamed the legacy selector component file from `TokenSelector.tsx` to
  `ShuyuanSelector.tsx`.
- Added typed demo-domain contracts under `demo_ui/src/domain/`.
- Added differentiated simulated Shuyuan factor, scenario-heatmap, and
  allocation-simulation data under `demo_ui/src/data/`.
- Added display helpers under `demo_ui/src/utils/demoDisplay.ts` so React
  components do not duplicate backend formulas.
- Preserved the static frontend-only boundary: no backend APIs, database,
  authentication, persistence, source-material edits, package changes, or
  backend business-logic changes.

Terminology status:

- User-facing demo UI copy uses 数元/Shuyuan terminology.
- The heatmap displays `数元消耗倍率`; no product-facing `legacy consumption label` copy
  remains in `demo_ui/`.
- Demo data is explicitly marked as simulated/demo with
  `evidence_level: demo_expert_assumption`, `source_type: demo_fixture`, and
  `is_demo_data: true` surfaced in the UI.
- The UI displays `not_applicable` and a clear reason for the Shapley simulation
  path when field-level marginal contribution inputs are missing.

Validation status:

- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -p no:cacheprovider
  tests/test_demo_ui_contract.py tests/test_no_legacy_public_terms.py` passed
  with 18 tests.
- `npm --prefix demo_ui run build` passed.
- `npm --prefix demo_ui run lint` was attempted and failed because
  `demo_ui/package.json` has no `lint` script. No package or lock file was
  modified because Phase 6 forbids package changes without approval.
- `git diff --check` had no output after the Phase 6 changes.

Residual risks:

- The generated `demo_ui/dist/` bundle contains built copies of disclosure text;
  it is a build artifact, not source of truth.
- Browser screenshot verification was not added as a required Phase 6 gate; the
  completed validation is contract, build, lint-script inventory, grep, and diff
  hygiene.

Phase 7 full integration can start after Phase 6 acceptance.

## 16. Phase 7 Full Integration Validation Status

Phase 7 performed full MVP integration validation and final architecture review.
No new product features, UI modules, package changes, source-material edits,
commits, resets, cleans, or artifact deletions were performed.

Local server status:

- The Phase 6 Vite dev server session started by the orchestrator was stopped
  with `Ctrl-C` before validation continued.

Validation commands and results:

- `git status --short --untracked-files=all`: completed; worktree remains
  intentionally dirty from prior uncommitted phases.
- `git ls-files --others --exclude-standard | sort`: completed; untracked
  files are Phase 0-6 source/docs/demo additions plus the known root duplicate
  source and non-authoritative project-flow note.
- `find src tests docs demo_ui -maxdepth 4 -type f | sort`: completed; current
  source, docs, tests, demo UI, generated build output, and vendor files were
  inventoried.
- `find src tests demo_ui -type d -name "__pycache__" -print || true`:
  completed; existing Python caches were inventoried and not deleted.
- `test -d demo_ui/dist && git status --ignored --short demo_ui/dist || true`:
  completed; `demo_ui/dist/` is ignored generated output.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -p no:cacheprovider`: passed
  with 126 tests and 10 expected deprecated compatibility-shim warnings.
- No-artifact Python syntax validation over `src/` and `tests/`: passed for 49
  Python files.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -p no:cacheprovider
  tests/test_demo_ui_contract.py tests/test_no_legacy_public_terms.py`: passed
  with 18 tests.
- `npm --prefix demo_ui run build`: passed.
- `npm --prefix demo_ui run lint`: attempted and failed because
  `demo_ui/package.json` has no `lint` script. No package or lock file was
  modified.
- Legacy product terminology grep: completed; remaining hits are allowlisted as
  preserved source-material wording, migration-plan notes, AGENTS.md guardrail
  wording, test enforcement regexes, or deprecated compatibility shim aliases.
- Safety/scope grep: completed; remaining hits are guardrail/test/doc
  assertions, preserved source-material wording, MAR absence assertions, and
  demo disclaimer or negative-scope statements.
- Hidden-channel grep: completed; remaining hits are compliance-multiplier
  rejection code/tests, hidden-score metadata tests proving metadata is ignored,
  and docs/grep commands documenting the guardrail.
- Public import boundary check: passed for `src.shuyuan_metering`,
  `src.quality_assessment`, `src.allocation`, and `src.reporting`.
- `git diff --check`: passed with no output after Phase 7 documentation.

Architecture review:

- Dependency direction is preserved:
  `quality_assessment -> shuyuan_metering -> allocation -> reporting -> demo_ui`.
- `shuyuan_metering` remains the canonical package for
  `base_shuyuan * scenario_coefficient * quality_adjustment_factor`, using
  `Decimal` and explicit audit fields.
- `shuyuan_metering` remains a deprecated shim/compatibility surface only.
- `quality_assessment` implements seven primary dimensions, seventeen
  secondary indicators, bounded scores, normalized weights, and deterministic
  quality-factor thresholds.
- `allocation` provides weighted-contribution, contract-ratio, and
  not-applicable Shapley simulation paths without hidden metadata scoring,
  hidden quality channels, hidden equal split, or pool leakage.
- `reporting` consumes supplied public result objects and does not recompute
  allocation, quality scoring, or Shuyuan metering. It does not generate MAR
  artifacts.
- `demo_ui` is static/presentation-only, uses 数元/Shuyuan terminology,
  displays the required simulated-data disclaimer, and shows Shapley
  `not_applicable` honestly.

Remaining generated/ignored artifact inventory:

- `demo_ui/dist/` is ignored generated build output.
- `demo_ui/node_modules/` is vendor dependency output and was not edited.
- `demo_ui/.vercel/` is local deployment metadata and was not edited.
- `demo_ui/tsconfig.tsbuildinfo` exists as TypeScript incremental metadata.
- `src/**/__pycache__/` and `tests/__pycache__/` exist from Python validation
  and were not deleted.

Known residual risks:

- `demo_ui/package.json` still has no `lint` script.
- Visual polish still needs human browser review.
- The shuyuan-metering allocation adapter import fallback remains technical
  debt for a later import-normalization cleanup.
- `src/shuyuan_metering/` is still a deprecated compatibility shim and should be
  removed only in a future explicitly scoped cleanup.
- Manual adjustments, fixed service fees, floors, and caps are not implemented.
- `compliance_audit_summary.md` remains an MVP summary and is not a legal
  certification.
- Root `shuyuan_prd_v1.md` and `shuyuan_project_flow.md` remain untracked and
  out of scope; they were not treated as authoritative source material.

Commit grouping recommendation:

1. Safety/source/planning docs: `AGENTS.md`, `docs/source_materials/`,
   `docs/codex_refactor_plan.md`, and contract docs.
2. Backend Shuyuan metering and deprecated legacy product term-weighting shim.
3. Quality assessment module and tests.
4. Allocation simulation module and tests.
5. Reporting artifacts module and tests.
6. Demo UI source, demo UI contract tests, and generated build-ignore hygiene.

Historical ready status, superseded by C3:

- The earlier repository-ready note was based on pre-C3 validation and is now
  superseded.
- A PR is not appropriate until C3 PRD consistency remediation is complete and
  current validation is reported.

Files requiring manual review:

- `docs/codex_refactor_plan.md`
- `docs/shuyuan_metering_contract.md`
- `docs/quality_assessment_contract.md`
- `docs/allocation_simulation_contract.md`
- `docs/reporting_contract.md`
- `src/shuyuan_metering/`
- `src/shuyuan_metering/`
- `src/quality_assessment/`
- `src/allocation/simulation.py`
- `src/reporting/`
- `demo_ui/`
- `tests/`

## 17. Pre-commit Cleanup C1 Status

C1 addresses the high-priority final-review issues before human commit
grouping. It is a cleanup-only phase and does not add product features.

Import policy:

- `import src.allocation as allocation` is supported from the repository root.
- `import src.reporting as reporting` is supported from the repository root.
- `sys.path.insert(0, "src"); import allocation` remains supported.
- `sys.path.insert(0, "src"); import reporting` remains supported.
- Allocation package internals use package-relative imports.
- Reporting package internals use package-relative imports; the reporting
  artifact module uses an explicit package-mode branch for the public
  allocation result type so both supported import modes work without broad
  `sys.path` mutation or hidden import failures.

Documentation cleanup:

- `docs/allocation_mvp_contracts.md` now points to `src/shuyuan_metering/` as
  the canonical Shuyuan preparation package.
- The canonical formula is documented as
  `measured_shuyuan_cost = base_shuyuan * scenario_coefficient * quality_adjustment_factor`.
- `src/shuyuan_metering/` is documented as a deprecated compatibility shim only.
- The old `clinical_value_weight * model_contribution_weight * scarcity_weight`
  formula is documented only as legacy compatibility, not the current MVP
  formula.
- Reporting is documented as not generating `mar_adjustment.csv` or MAR
  artifacts.
- Allocation simulation is documented with `WeightedContributionAllocator`,
  `ContractRatioAllocator`, and `ShapleySimulationAllocator` / `not_applicable`
  behavior.
- Metadata is reaffirmed as trace context only, not a hidden scoring channel.
- Compliance risk is reaffirmed as not a pricing multiplier.

Commit-hygiene notes:

- Root `shuyuan_prd_v1.md` and `shuyuan_project_flow.md` remain
  non-authoritative untracked files and must be excluded from commit unless a
  human explicitly promotes them.
- `demo_ui/package.json` and `demo_ui/package-lock.json` should be included
  only if committing the demo app.
- `demo_ui/vercel.json` requires a human deployment-surface decision before
  inclusion.
- No legacy engine refactor was performed. `src/engines/` and
  `scripts/run_uploaded_task.py` remain untouched.

## 18. DAUS Contribution Utility Layer

DAUS adds a new Data Asset Utility Shapley layer between Shuyuan metering and
allocation. It is the contribution-attribution algorithm surface for adjusted
Shuyuan, participant DAUS score, contribution share, source type, confidence,
assumptions, and audit records.

Boundary decisions:

- DAUS consumes public contribution evidence from Shuyuan metering, quality
  outputs, expert estimates, contract assumptions, or labelled simulation.
- DAUS is not pricing, MAR, database persistence, authentication, production
  API integration, or legal certification.
- Shapley/marginal contribution calculation is positioned inside DAUS when
  field/model contribution evidence is available.
- Allocation consumes DAUS or other prepared public contribution weights, then
  applies scheme simulation, contract constraints, role-pool ratios, manual
  confirmation boundaries, and audit disclosure.
- Reporting may render a supplied public DAUS result, but must not calculate
  DAUS.
- Demo UI copy should describe DAUS contribution attribution first and
  Shapley as an optional marginal-contribution method.

Validation for the DAUS phase must include targeted `tests/test_daus*.py`, the
relevant allocation/reporting tests, no-artifact syntax validation for changed
Python files, and `git diff --check`.

### DAUS cleanup

The long-term DAUS duplication risk has been removed by making
`src/shuyuan_metering/daus.py` a deprecated compatibility surface only.

- Canonical DAUS implementation: `src/daus/`.
- Legacy path: `src/shuyuan_metering/daus.py`.
- Legacy status: compatibility shim for old imports from
  `shuyuan_metering` / `shuyuan_metering.daus`.
- Allowed legacy behavior: translate old input/result objects and delegate to
  canonical `calculate_daus()` or `daus_result_to_contribution_input_batch()`.
- Forbidden legacy behavior: new DAUS formulas, independent weighted scoring,
  Shapley logic, allocation algorithms, pricing, MAR, database/auth, or
  production integration.

## 19. Software Copyright P0 Material Cleanup

P0 cleanup for Chinese software copyright application preparation:

- Recommended unified application name:
  `医疗数据数元计量与收益分配模拟系统 V1.0`.
- Added `docs/software_copyright_application_materials.md` as the working
  material base for the design manual, source-code scope, dependency
  declaration, and code-page selection.
- Replaced remaining obsolete DAUS expansion wording in active repo guidance
  with `Data Asset Utility Shapley`.
- Confirmed generated or third-party material should be excluded from source
  submission, including `demo_ui/node_modules/`, `demo_ui/dist/`, lock files,
  caches, and `docs/source_materials/`.
- `src/token_weighting/` remains a deprecated compatibility shim and should not
  be treated as the primary originality evidence for copyright source-code
  pages.

## 20. Shuyuan Scenario Coefficient P1 Cleanup

P1 cleanup for the Shuyuan metering contract:

- Unified `ScenarioCoefficient` validation to positive-only semantics:
  `scenario_coefficient > 0`.
- Removed the previous narrow product-range constraint from the canonical
  Shuyuan metering contract.
- Updated direct Shuyuan measurement tests to prove small and large positive
  coefficients are accepted while zero and negative coefficients are rejected.
- No allocation logic, DAUS logic, reporting generation, or demo UI behavior was
  changed.

P2/P3 follow-up items remain deferred:

- If product governance needs recommended scenario-coefficient bands, model
  them outside the low-level schema as configuration guidance or rule policy.
- If UI/reporting should display recommended coefficient ranges, handle that in
  a later presentation/reporting task without changing the metering formula.

Tiny documentation cleanup:

- The deferred P2/P3 continuation above is retained only as a plan note for
  future UI/reporting presentation work. It is not part of the software
  copyright claim and does not change Shuyuan runtime behavior.
