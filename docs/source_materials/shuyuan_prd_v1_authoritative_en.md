# Authoritative Working Translation - Shuyuan PRD v1.0

Source path:
`/Users/apple/Desktop/summerIntern/数元——医疗数据资源的科学计量、动态定价、收益分配智能平台.docx`

Authority statement:
This file is a working English translation and structured extraction of the
original Chinese PRD. The original Chinese file under
`/Users/apple/Desktop/summerIntern` is the highest authority. If this working
translation conflicts with the original Chinese PRD, the original Chinese PRD
wins.

## Product Positioning

The product is an intelligent value calculation and cooperation-agreement
support engine for medical data circulation. It supports value calculation,
multi-scheme revenue allocation simulation, negotiation support, and report and
audit outputs for pilot cooperation projects.

The platform provides a value language and calculation tool. It does not
produce medical data, define final market prices by itself, train medical large
models, or issue financial assets.

## Shuyuan Definition

Shuyuan / 数元 is a standardized, non-transferable measurement unit for the
value contribution of medical data fields in a specific scenario.

It is:

- an internal measurement unit for relative field value contribution;
- a value ruler for metering, value calculation support, allocation simulation,
  and audit explanation;
- not a blockchain token, cryptocurrency, security, digital asset ownership
  proof, or large-language-model text Token.

## MVP Formula

The exact MVP formula from the PRD is:

```text
字段调用数元成本 = 基础数元 × 场景系数 × 质量调整因子
```

English equivalent:

```text
field_call_shuyuan_cost = base_shuyuan
                         * scenario_coefficient
                         * quality_adjustment_factor
```

## Formula Factors

`基础数元` / base Shuyuan:
The baseline value score for a standard medical field. In the MVP, the
laboratory experts maintain a standard-medical-field to base-Shuyuan mapping.
The PRD examples include diagnosis code, pathology grade, gene mutation result,
and white blood cell count with different base values.

`场景系数` / scenario coefficient:
The multiplier that reflects how the same field changes value across medical
application scenarios. In the MVP, experts configure scenario-field category
coefficient matrices. Future real model contribution data may calibrate or
replace expert coefficients.

`质量调整因子` / quality adjustment factor:
The field/project quality adjustment. PRD examples are:

- score >= 90 -> 1.1
- score >= 70 -> 1.0
- score < 60 -> 0.8

Compliance risk is not handled through the quality factor. Compliance risk is
controlled through independent authorization, permission, approval, and audit
policies.

## Product Architecture

The PRD defines four module groups:

1. Resource management and compliance registration.
2. Value assessment and Shuyuan metering.
3. Intelligent simulation and revenue allocation.
4. Reporting and audit support.

## Main Flow

The main flow is:

1. Project initialization: create project, scenario, participants, and roles.
2. Data resource registration: upload field catalog and data dictionary;
   register authorization scope and desensitization status.
3. Value standardization: map raw fields to standard medical fields and attach
   base Shuyuan values.
4. Assessment and metering: run quality assessment, load scenario
   coefficients, and enter or estimate utility/contribution inputs.
5. Intelligent simulation and negotiation support: input total revenue pool,
   run multiple allocation simulation schemes, compare results, and generate a
   negotiation-support report.
6. Output and support: confirm the final negotiated scheme and output formal
   reports and audit summaries for contract attachment or exchange listing
   materials.

## Contribution Input Source Types

Contribution inputs must clearly identify their source type:

- measured data / 实测数据
- expert estimate / 专家估算
- contract agreement / 合同约定

## Allocation and Shapley Semantics

Shapley is part of the intelligent simulation and revenue allocation module.

The PRD semantics are:

- Shapley is an optional allocation simulation algorithm.
- It is available when field-level model contribution estimate inputs exist.
- Missing field-level model contribution estimates must return
  input-insufficient / not_applicable behavior.
- The system must not fabricate Shapley allocation from generic
  participant-level utility scores.
- Shapley is not an unconditional final contract split.
- Final formal allocation depends on negotiation, contract constraints,
  authorization scope, and manual confirmation.

Other simulation schemes include weighted contribution scoring and contract
agreement ratio allocation. Contract-ratio allocation is separate from Shapley.

## Contract Constraints and Manual Calibration

The PRD requires support for:

- fixed service fees;
- floors;
- caps;
- manual calibration;
- manual calibration reason;
- adjustment magnitude;
- approver.

Manual calibration must be traceable and must not hide a fabricated algorithmic
result.

## Required Reports

The PRD-required report/output names are:

- 《医疗数据价值与收益分配模拟分析报告》
- 《医疗数据质量评估报告》
- 《数元计量与计价说明》
- 《收益分配计算确认书》
- 《数据合规流通审计摘要》

The compliance summary must not claim unsupported legal certification.

## Full-Process Audit Log Events

The PRD requires audit traces for:

- data upload;
- mapping modification;
- rule configuration;
- calculation run;
- report export.

## P1 Roadmap

These are P1 evolution items, not C3 MVP blockers:

- real model contribution integration, including SHAP or feature importance;
- dynamic coefficient/pricing optimization;
- Nucleolus;
- automated compliance checks.

## Non-Goals

The PRD explicitly excludes:

- full hospital raw-data middle platform;
- medical large model training;
- automatic accounting entry / asset securitization;
- blockchain token issuance/trading.

