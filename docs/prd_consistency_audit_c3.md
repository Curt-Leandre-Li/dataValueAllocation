# C3 PRD Consistency Audit

Audit date: 2026-06-06.

Authority:

- Original PRD:
  `/Users/apple/Desktop/summerIntern/数元——医疗数据资源的科学计量、动态定价、收益分配智能平台.docx`
- Original quality source:
  `/Users/apple/Desktop/summerIntern/数据资产 质量评估要求.pdf`

## Overall PRD Alignment

The repository is not yet fully PRD-consistent. C3 source reset is complete
after the authoritative working markdown files are generated, and C3b-C3f have
closed the Shapley, contribution-source, contract-constraint, quality-assumption,
local reporting-alignment, and local demo UI validation gaps. Several PRD
platform-scope registration gaps remain.

The current implementation contains substantial MVP building blocks:
Shuyuan metering, quality assessment, allocation simulation, reporting, and an
untracked presentation demo UI. These are not yet sufficient to claim full PRD
consistency because real source registration and
authorization/desensitization registration remain outside the completed C3f
scope.

## P0 Gaps

- Shapley must be documented and implemented as conditional allocation
  simulation only when field-level model contribution estimate inputs exist.
- Legacy `AllocationPipeline` behavior still uses a stable participant-level
  utility path and must not be described as PRD-complete Shapley simulation.
- Contract constraints for fixed service fees, floors, caps, and manual
  calibration have C3c allocation-simulation support and C3e reporting
  disclosure when supplied by public scheme results; final formal confirmation
  remains a separate business/legal process.
- Manual calibration records reason, adjustment magnitude, and approver in
  allocation simulation and must conserve the participant pool.
- Contribution inputs now carry explicit allocation provenance source typing:
  measured_data / expert_estimate / contract_agreement, with `simulation`
  allowed only for clearly labelled DAUS/demo simulation evidence.
- DAUS is now the contribution-utility layer between Shuyuan metering and
  allocation. Shapley/marginal contribution calculation belongs in DAUS when
  field/model contribution evidence exists; final allocation still combines
  contract constraints, role-pool ratios, negotiation/manual confirmation, and
  audit records.
- The 60 <= score < 70 -> 0.9 quality-factor band is now exposed as an
  implementation assumption pending product approval, not a PRD fact.
- C3e reporting now exposes PRD formal report names, required quality report
  fields, contribution source typing, contract constraints, the 60-70 quality
  assumption, and full-process audit event types for local MVP artifacts.
- C3f demo UI now validates the local presentation surface, includes static
  PRD-facing expert configuration, and shows resource/compliance registration
  as required but not executed in the local demo.
- Real source registration plus authorization scope and desensitization
  registration are still implementation gaps.

## P1 Roadmap Items

These are P1 evolution items, not C3 MVP blockers:

- real model contribution / SHAP integration;
- dynamic coefficient/pricing optimization;
- Nucleolus;
- automated compliance checks.

## Shapley Status

Shapley is part of the PRD intelligent simulation and revenue allocation module.
It is an optional simulation algorithm, not an unconditional final contract
split. It is available only when field-level model contribution estimates exist.
When those inputs are missing, output must be input-insufficient /
not_applicable rather than fabricated from generic participant-level utility
scores.

C3b update: `ShapleySimulationAllocator` has PRD-facing conditional semantics.
The legacy `AllocationPipeline` prepared-utility path is documented and
diagnosed as legacy compatibility. PRD-facing `AllocationPipeline` usage
requires the `AllocationPipeline.for_prd_simulation(...)` factory plus an
explicit field-level model contribution input source; otherwise it returns
not_applicable/input-insufficient diagnostics.

C3b.1 update: canonical PRD-facing pipeline callers should use
`AllocationPipeline.for_prd_simulation(...)`; allocation tests now use that
factory for PRD-facing checks. Legacy prepared-utility pipeline behavior remains
available only as compatibility behavior through
`AllocationPipeline.for_legacy_prepared_utility(...)` in allocation tests and
old callers, and its diagnostics state that it is not PRD-facing Shapley.

## Formula Status

The PRD formula is:

```text
字段调用数元成本 = 基础数元 × 场景系数 × 质量调整因子
```

The repository has a `src/shuyuan_metering/` package that is the canonical
formula surface. C3 must continue to preserve one canonical formula source and
must not reintroduce a separate legacy metering package.

## Quality Status

The quality source defines seven primary indicators and seventeen secondary
indicators. The scoring model is two-level weighted aggregation with scores in
`[0, 100]` and weights summing to 1 at each level.

The PRD examples specify quality-factor examples for `>=90`, `>=70`, and `<60`.
The 60-70 -> 0.9 band is not in the PRD examples. C3d keeps the band as an MVP
implementation assumption pending product approval and exposes that assumption
through `QualityAdjustmentRecommendation.assumptions` and
`QualityAssessmentResult.assumptions`.

Compliance risk must not be handled as a quality-factor multiplier.

## Allocation and Contract Status

Weighted contribution and contract-ratio simulation are separate schemes.
DAUS prepares contribution-utility scores before allocation. Shapley requires
field-level model contribution estimates and is a DAUS marginal-contribution
method, not a direct final contract split. Final formal allocation may include
negotiation results, authorization scope, contract constraints, role-pool
ratios, and manual confirmation.

C3c update: allocation simulation now supports explicit contribution source
typing, fixed service fees, floors, caps, and traceable manual calibration.
Source type is provenance only and does not alter allocation scores. Fixed
service fees are recorded separately from participant allocations. Floor/cap
and manual-calibration failures return structured `not_applicable` results
instead of invalid or non-conserved allocations.

Remaining boundary: these constraints support simulation and negotiation; they
do not by themselves confirm a final signed contract split.

## Reporting Status

C3e update: reporting is PRD-formal for local MVP artifact output. Existing
English filenames remain stable for compatibility, while the report contents
expose the required PRD report names:

- 《医疗数据价值与收益分配模拟分析报告》
- 《医疗数据质量评估报告》
- 《数元计量与计价说明》
- 《收益分配计算确认书》
- 《数据合规流通审计摘要》

The compliance summary must remain an audit summary and must not claim legal
certification.

Quality reports include the required fields for assessment object, purpose,
method, scope, indicators and calculation method, implementation process,
result, issue analysis, application scenario, and report user. Missing demo
values are written as explicit `not_provided_in_demo` placeholders.

Reporting surfaces C3c contribution source types as provenance only and exposes
fixed service fees, floor/cap diagnostics, manual adjustment magnitude/reason/
approver, and invalid/not-applicable constraint diagnostics when they are
present in public allocation simulation results.

Reporting can also render a supplied public DAUS result. It explains adjusted
Shuyuan, DAUS score, contribution share, Shapley usage, source type, confidence,
assumptions, and audit notes without recalculating DAUS.

The C3d 60-70 quality-factor band remains an implementation assumption pending
product approval. C3e surfaces
`implementation_assumption_pending_product_approval` in the quality report and
assumptions payload when supplied by the public quality result.

The audit log schema supports `data_upload`, `mapping_modification`,
`rule_configuration`, `calculation_run`, and `report_export`. Local reporting
emits completed calculation/report-export events and marks upload/mapping/rule
steps as `not_executed_in_demo` when they were not actually performed.

## Demo UI Status

C3f update: demo_ui remains a presentation-only local React/Vite demo. It now
includes:

- PRD-facing expert configuration for base Shuyuan mappings, scenario
  coefficients, and quality-factor policy;
- explicit `implementation_assumption_pending_product_approval` disclosure for
  the 60-70 -> 0.9 quality factor band;
- resource/compliance registration boundary copy for field catalog upload,
  data dictionary upload, authorization scope, and desensitization status;
- honest Shapley `not_applicable` behavior for the formal scheme plus a
  separate simulated contribution explainer;
- artifact hygiene that keeps `node_modules/`, `dist/`, `.vercel/`,
  `*.tsbuildinfo`, and `sample_artifacts/` out of source.

C3f validation passed:

```text
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q tests/test_demo_ui_contract.py tests/test_no_token_public_terms.py
19 passed

npm --prefix demo_ui test
1 passed, 5 tests passed

npm --prefix demo_ui run build
build passed
```

There is no `lint` script in `demo_ui/package.json`; C3f did not add one.
Generated local build artifacts remain ignored and should not be committed.

## Test Status

No C3 validation result is implied by this audit file. Current status documents
must report only validation commands actually run in the current C3 phase.

## Recommended Phases C3a-C3f

- C3a: docs/instruction truth reset.
- C3b: Shapley and allocation semantics.
- C3c: contribution source typing and contract constraints.
- C3d: quality factor mapping disclosure.
- C3e: PRD-formal reporting alignment.
- C3f: demo UI validation / commit decision.
