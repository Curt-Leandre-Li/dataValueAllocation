# Unicom Medical Data Assetization Demo Outline

## Positioning

This demo presents a medical data value allocation MVP. DAUS converts prepared
participant evidence into contribution-utility weights, and allocation consumes
those weights for transparent simulation results.

## Current Scope

- Accept prepared participant inputs, not raw uploads or demo-specific columns.
- Use participant identifiers, sample counts, feature counts, and DAUS or other
  prepared contribution signals as allocation inputs.
- Compute contribution-based allocation simulation from prepared weights.
- Describe Shapley only as a conditional DAUS marginal-contribution method
  available when field-level model contribution estimate inputs exist.
- Return allocation results for downstream review and reporting.

## Boundary Statements

- Quality assessment is upstream governance and readiness input. It is not a
  direct allocation weight in the current phase.
- Pricing and valuation are next-phase modules, not current implementation.
- Ingestion, frontend, pricing, and valuation should not be described as
  already implemented by this MVP.
- Demo UI build should not be described as passed unless it has actually passed
  in the current worktree.
- Leadership wording for missing Shapley inputs: `字段级模型贡献估算输入不足时，DAUS
  Shapley 测算显示为不适用，不编造实测贡献结果。`

## Demo Flow

1. Explain the medical data assetization problem: multiple contributors need a
   defensible value allocation method.
2. Show the MVP boundary: allocation starts from prepared participant inputs.
3. Explain the DAUS and allocation model: DAUS generates contribution utility
   weights, allocation applies simulation schemes and constraints.
4. Show the output contract: participant allocation results and diagnostics.
5. Close with roadmap boundaries: pricing, valuation, and broader product
   workflow come next.
