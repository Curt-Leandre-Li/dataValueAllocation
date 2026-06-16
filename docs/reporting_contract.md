# Reporting Contract

Reporting is the MVP-facing artifact contract for demos and local output review.
It consumes supplied public result objects and writes deterministic local files.

C3e aligns the local reporting artifacts with the authoritative PRD report
names, required quality-report fields, contribution source typing, contract
constraint disclosure, quality-factor assumption disclosure, and full-process
audit event schema. Reporting remains a local MVP artifact writer, not a legal
certification system or production compliance platform.

## Public Inputs

The legacy allocation artifact writer consumes:

- public `AllocationResult`
- explicit run metadata such as run id, scenario, and demo disclosure

The Shuyuan MVP artifact writer consumes a `ShuyuanReportingBundle` containing:

- `ReportingRunInput`
- public allocation result object
- public quality assessment result object, when available
- public Shuyuan measurement result objects, when available
- public DAUS result object, when available
- public allocation simulation result object, when available
- optional quality-report field values supplied as explicit reporting input
- explicit `ReportAssumption` entries

Reporting does not run allocation, quality scoring, or Shuyuan metering. It only
summarizes values supplied by upstream public contracts.
Reporting also must not run DAUS scoring; it may only render a supplied public
DAUS result object.

## Public Reporting Contracts

- `AllocationArtifactPaths`
- `ReportingArtifact`
- `ReportingArtifactManifest`
- `ReportAssumption`
- `AuditLogEntry`
- `ReportingRunInput`
- `ShuyuanReportingBundle`

## Artifacts

The legacy MVP artifacts remain:

```text
metrics.json
run_summary.json
source_level_allocation.csv
demo_summary_report.md
```

The Shuyuan MVP reporting bundle also writes:

```text
quality_assessment_report.md
shuyuan_metering_statement.md
allocation_simulation_comparison.csv
allocation_confirmation_statement.md
compliance_audit_summary.md
assumptions.json
audit_log.jsonl
```

All artifacts are written only under the caller-provided output directory.

## PRD Report Alignment

Required PRD report/output names:

- `demo_summary_report.md`: 《医疗数据价值与收益分配模拟分析报告》
- `quality_assessment_report.md`: 《医疗数据质量评估报告》
- `shuyuan_metering_statement.md`: 《数元计量与计价说明》
- `allocation_confirmation_statement.md`: 《收益分配计算确认书》
- `compliance_audit_summary.md`: 《数据合规流通审计摘要》

Required quality report fields:

- `assessment_object` / 评估对象
- `assessment_purpose` / 评估目的
- `assessment_method` / 评估方法
- `assessment_scope` / 评估范围
- `indicator_method` / 评估指标及计算方法
- `implementation_process` / 评估实施过程
- `assessment_result` / 评估结果
- `quality_issue_analysis` / 质量问题分析
- `application_scenario` / 应用场景
- `report_user` / 报告使用人

If a required field is not supplied by the reporting caller, the report writes a
`not_provided_in_demo` value instead of fabricating a real assessment fact.

The quality report surfaces the seven primary quality dimensions and all
secondary indicators supplied by the public `QualityAssessmentResult`. It also
states the `[0, 100]` score bounds, the supplied quality adjustment factor, and
the weighted-aggregation basis. If the 60-70 score band produces factor `0.9`,
the report and `assumptions.json` must include:

```text
implementation_assumption_pending_product_approval
```

This is an MVP implementation assumption pending product approval, not a PRD
fact.

## Contribution Source and Contract Constraint Disclosure

Reporting surfaces C3c contribution source types:

- `measured_data`
- `expert_estimate`
- `contract_agreement`
- `simulation`

Source type is provenance only. Reporting does not use source type as a hidden
scoring multiplier.

Reporting also surfaces public allocation-simulation constraint results when
they are supplied:

- fixed service fee recipient, amount, and reason;
- participant floor and cap diagnostics;
- manual adjustment magnitude, reason, and approver;
- invalid or not-applicable constraint diagnostics.

If no contract constraints are present, the allocation confirmation statement
states that no contract constraints were configured.

## DAUS Reporting Disclosure

When a public DAUS result is supplied, reporting includes a DAUS explanation
section. The section discloses:

- DAUS contribution-utility scoring status;
- participant vectors;
- adjusted Shuyuan;
- DAUS score;
- contribution share;
- whether Shapley/marginal contribution calculation was used;
- the supplied algorithm strategy, including `md_dshap` when present;
- supplied MD-DShap matrix metadata such as task count, updated task ids,
  unchanged task ids, cache hits, cache misses, and audit notes;
- whether the evidence is measured, expert-estimated, contract-agreed, or
  simulated;
- assumptions and audit notes.

The section must state that DAUS is negotiation and simulation support. It is
not final price adjudication or a signed contract split.

Reporting must not construct MD-DShap tasks, recompute matrix columns, infer
cache state, or turn missing task evidence into a Shapley result. It only
renders the public DAUS result object supplied by upstream code.

Required full-process audit log event types:

- `data_upload`
- `mapping_modification`
- `rule_configuration`
- `calculation_run`
- `report_export`

The local MVP reporting writer emits `calculation_run` and `report_export`
events for report generation. It can represent `data_upload`,
`mapping_modification`, and `rule_configuration`; when those actions did not
occur in the local MVP, they are recorded as `not_executed_in_demo` rather than
as false real-world events.

## Boundaries

Reporting must not import allocator internals, utility builders, allocation
pipelines, ingestion internals, production APIs, persistence, authentication,
deployment code, or frontend state.

Reporting must not recompute allocation, recompute quality scoring, recompute
the Shuyuan metering formula, fabricate missing outputs, or use metadata as a
hidden scoring channel.

`mar_adjustment.csv` is not generated by this module. No MAR logic exists in
reporting.

`compliance_audit_summary.md` is an MVP summary only. It is not a legal
certification.

The compliance summary must not claim legal certification.
