# Unicom Demo Script

## Opening

Today we are showing a medical data value allocation MVP. The current scope is
the allocation layer only. The demo starts after participant-level data has
already been prepared.

## Problem

Medical data assetization requires a defensible way to allocate value among
contributors. A simple flat split is not enough when participants contribute
different sample volumes, feature breadth, and model utility.

## MVP Explanation

This allocation MVP takes prepared participant inputs and computes
contribution-based allocation simulation results. The inputs include participant
identity, sample count, feature count, and an explicit contribution signal.

Shapley should be described carefully: it is a conditional revenue allocation
simulation available when field-level model contribution estimate inputs exist.
If those inputs are missing, the system should say “输入不足/不适用” rather than
fabricating a result. Shapley is not an unconditional final signed contract
split.

Quality assessment belongs upstream as governance and readiness input. In this
phase, quality is not a direct allocation weight.

## Boundary Clarification

This demo does not claim that ingestion, frontend workflow, pricing, or
valuation are implemented. Pricing and valuation are next-phase modules.

Do not claim demo UI build passed unless npm build has actually passed in the
current worktree.

## Close

The takeaway is a clear allocation boundary: prepared participant inputs go in,
contribution-based allocation results come out, and future modules can build on
that contract without mixing pricing, valuation, or governance logic into the
allocation layer.
