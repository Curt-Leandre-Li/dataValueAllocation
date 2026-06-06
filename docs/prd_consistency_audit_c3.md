# C3 PRD Consistency Audit

Audit date: 2026-06-06.

Authority:

- Original PRD:
  `/Users/apple/Desktop/summerIntern/数元——医疗数据资源的科学计量、动态定价、收益分配智能平台.docx`
- Original quality source:
  `/Users/apple/Desktop/summerIntern/数据资产 质量评估要求.pdf`

## Overall PRD Alignment

The repository is not yet PRD-consistent. C3 source reset is complete after the
authoritative working markdown files are generated, but remediation is still in
progress.

The current implementation contains substantial MVP building blocks:
Shuyuan metering, quality assessment, allocation simulation, reporting, and an
untracked presentation demo UI. These are not yet sufficient to claim full PRD
consistency because contract constraints, formal report alignment, source
typing, Shapley semantics, and demo UI validation/commit state still need C3
cleanup.

## P0 Gaps

- Shapley must be documented and implemented as conditional allocation
  simulation only when field-level model contribution estimate inputs exist.
- Legacy `AllocationPipeline` behavior still uses a stable participant-level
  utility path and must not be described as PRD-complete Shapley simulation.
- Contract constraints for fixed service fees, floors, caps, and manual
  calibration are missing or partial.
- Manual calibration must record reason, adjustment magnitude, and approver.
- Contribution inputs need explicit source typing:
  measured_data / expert_estimate / contract_agreement.
- The 60 <= score < 70 -> 0.9 quality-factor band is an implementation
  assumption pending product approval, not a PRD fact.
- Reporting is partial relative to the PRD formal report names and required
  quality report fields.
- Full-process audit event coverage needs explicit support for data upload,
  mapping modification, rule configuration, calculation run, and report export.
- Authorization scope and desensitization registration are missing or partial.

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
diagnosed as legacy compatibility. `AllocationPipeline(prd_shapley_semantics=True)`
requires an explicit field-level model contribution input source and otherwise
returns not_applicable/input-insufficient diagnostics.

## Formula Status

The PRD formula is:

```text
字段调用数元成本 = 基础数元 × 场景系数 × 质量调整因子
```

The repository has a `src/shuyuan_metering/` package that is intended to be the
canonical formula surface. C3 must continue to preserve one canonical formula
source and keep `src/token_weighting/` as deprecated compatibility only.

## Quality Status

The quality source defines seven primary indicators and seventeen secondary
indicators. The scoring model is two-level weighted aggregation with scores in
`[0, 100]` and weights summing to 1 at each level.

The PRD examples specify quality-factor examples for `>=90`, `>=70`, and `<60`.
The 60-70 -> 0.9 band is not in the PRD examples and must be labeled as an
implementation assumption pending product approval.

Compliance risk must not be handled as a quality-factor multiplier.

## Allocation and Contract Status

Weighted contribution and contract-ratio simulation are separate schemes.
Shapley requires field-level model contribution estimates. Final formal
allocation may include negotiation results, authorization scope, contract
constraints, and manual confirmation.

Current gaps include fixed service fees, floors, caps, and traceable manual
calibration.

## Reporting Status

Current reporting is partial relative to the PRD. Required PRD report names are:

- 《医疗数据价值与收益分配模拟分析报告》
- 《医疗数据质量评估报告》
- 《数元计量与计价说明》
- 《收益分配计算确认书》
- 《数据合规流通审计摘要》

The compliance summary must remain an audit summary and must not claim legal
certification.

## Demo UI Status

demo_ui source exists as untracked files in the current worktree; npm build has
not yet been run in this C3 phase; do not claim build passed until validated.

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
