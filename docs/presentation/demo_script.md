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
contribution-based allocation results. The inputs include participant identity,
sample count, feature count, and a model utility signal. The allocation logic is
Shapley-style: it is designed to connect each participant's allocation to their
contribution to model utility.

Quality assessment belongs upstream as governance and readiness input. In this
phase, quality is not a direct allocation weight.

## Boundary Clarification

This demo does not claim that ingestion, frontend workflow, pricing, or
valuation are implemented. Pricing and valuation are next-phase modules.

## Close

The takeaway is a clear allocation boundary: prepared participant inputs go in,
contribution-based allocation results come out, and future modules can build on
that contract without mixing pricing, valuation, or governance logic into the
allocation layer.
