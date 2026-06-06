# Allocation Model Explanation

## Purpose

The allocation module estimates how value should be distributed across medical
data contributors. It is an MVP boundary for contribution-based allocation, not
a full pricing, valuation, ingestion, or product workflow.

## Inputs

The allocation layer consumes prepared participant-level inputs:

- participant identifier and display name
- sample count
- feature count
- model utility signal
- non-scoring metadata for traceability

Quality assessment can inform upstream governance or readiness decisions before
allocation. It is not used as a direct allocation weight in the current model.

## Allocation Logic

The model is contribution-based. Each participant is evaluated through prepared
signals and a model utility measure. This can support allocation simulation, but
it must not be presented as an unconditional final signed contract split.

Per PRD, Shapley is a conditional revenue allocation simulation available when
field-level model contribution estimate inputs exist. If those inputs are
missing, the system should return input-insufficient / not_applicable instead
of fabricating a Shapley result from generic participant-level utility scores.

Leadership wording:

```text
Shapley 方案是有条件的收益分配模拟：只有在具备字段级模型贡献估算输入时才适用。
如果缺少这些输入，系统应明确显示“输入不足/不适用”，不能编造结果。
最终正式分配仍需结合谈判结果、合同约束、授权范围和人工确认。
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
