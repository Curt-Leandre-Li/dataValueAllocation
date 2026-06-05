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
signals and a model utility measure, then allocated value using Shapley-style
contribution logic. The goal is to make allocation explainable by each
participant's contribution to the overall utility, rather than by hidden scores
or manual weights.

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
