# Allocation Model Explanation

## Purpose

The allocation module simulates how prepared contribution weights may be used in
revenue allocation scenarios. DAUS produces the contribution-utility weights
upstream. Allocation is not a full pricing, valuation, ingestion, or product
workflow.

## Inputs

The allocation layer consumes prepared participant-level inputs:

- participant identifier and display name
- sample count
- feature count
- DAUS score or other prepared contribution signal
- non-scoring metadata for traceability

Quality assessment can inform upstream governance or Shuyuan/DAUS preparation.
It is not used as a hidden direct allocation weight.

## Allocation Logic

The allocation model consumes prepared contribution weights, such as DAUS
scores, and applies simulation schemes plus contract constraints. This can
support negotiation, but it must not be presented as an unconditional final
signed contract split.

Per DAUS design, Shapley/marginal contribution calculation sits in the DAUS
contribution-utility layer. It is available when field-level model contribution
estimate inputs exist. If those inputs are missing, DAUS or allocation-facing
simulation should return input-insufficient / not_applicable instead of
fabricating a Shapley result from generic participant-level utility scores.

Leadership wording:

```text
DAUS 是贡献效用评分层：Shapley/边际贡献只是在具备字段级模型贡献估算输入时使用的贡献测算方法。
如果缺少这些输入，系统应明确显示“输入不足/不适用”，不能编造实测贡献结果。
最终正式分配仍需结合谈判结果、合同约束、角色池比例、授权范围、人工确认和审计记录。
```

Metadata is not a scoring channel. It may help identify or trace a run, but it
must not change allocation output.

## Outputs

The allocation result provides:

- participant-level raw contribution
- normalized share
- allocated amount
- run-level total allocated amount
- diagnostics

## Out Of Scope For This Phase

- Raw ingestion and upload parsing
- Frontend workflow
- Pricing engine
- Valuation engine
- Database or deployment integration
- Claims that demo UI build passed unless validated in the current worktree
