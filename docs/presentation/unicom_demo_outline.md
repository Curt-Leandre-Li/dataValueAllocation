# Unicom Medical Data Assetization Demo Outline

## Positioning

This demo presents a medical data value allocation MVP. The current phase is
allocation only: it shows how prepared participant-level contribution inputs can
be converted into transparent allocation results.

## Current Scope

- Accept prepared participant inputs, not raw uploads or demo-specific columns.
- Use participant identifiers, sample counts, feature counts, and model utility
  signals as allocation inputs.
- Compute contribution-based allocation with Shapley-style contribution logic.
- Return allocation results for downstream review and reporting.

## Boundary Statements

- Quality assessment is upstream governance and readiness input. It is not a
  direct allocation weight in the current phase.
- Pricing and valuation are next-phase modules, not current implementation.
- Ingestion, frontend, pricing, and valuation should not be described as
  already implemented by this MVP.

## Demo Flow

1. Explain the medical data assetization problem: multiple contributors need a
   defensible value allocation method.
2. Show the MVP boundary: allocation starts from prepared participant inputs.
3. Explain the allocation model: model utility signal plus Shapley-style
   contribution logic.
4. Show the output contract: participant allocation results and diagnostics.
5. Close with roadmap boundaries: pricing, valuation, and broader product
   workflow come next.
