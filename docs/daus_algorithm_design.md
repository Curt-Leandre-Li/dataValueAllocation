# DAUS Algorithm Design

DAUS means Data Asset Utility Shapley. It is a Shapley-value variant for
auditable data-asset contribution attribution.

Traditional Data Shapley defines coalition utility as model performance:

```text
v(S) = model_performance(S)
```

DAUS replaces that model-performance utility with an auditable data-asset
utility function:

```text
v_DAUS(S) = utility_score(S)
```

For participant `i`, DAUS still follows Shapley-style marginal contribution:

```text
marginal_i(S) = v_DAUS(S union {i}) - v_DAUS(S)
```

DAUS is not a pricing module, not a simple weighted table, and not a direct
final-contract allocation algorithm. Its job is to transform multi-party,
multi-field, multi-scenario contribution evidence into explainable and
auditable participant contribution attribution that can be consumed by
allocation simulation.

## Core And Adapter Boundary

DAUS is split into two layers:

- DAUS Core: domain-neutral contribution evidence, data-asset utility
  calculation, optional Shapley marginal contribution, contribution share, and
  audit record.
- Project adapters: project-specific mapping into and out of DAUS Core.

DAUS Core must not depend on Shuyuan metering, allocation, reporting, demo UI,
medical scenes, hospital participants, or other project semantics.

Stable Core API objects:

- `ContributionSubject`
- `ContributionSignal`
- `UtilityComputationInput`
- `SubjectUtilityResult`
- `UtilityComputationResult`
- `AuditRecord`

Deprecated compatibility aliases may remain temporarily for
dataValueAllocation migration, but new Core code should use the stable names
above:

- `DAUSContributionInput` is a legacy input shape. New callers should use
  `UtilityComputationInput`.
- `DAUSParticipantVector` is a legacy-compatible result vector. New callers
  should treat it as `SubjectUtilityResult`.
- `DAUSResult` is a legacy-compatible result container. New callers should
  treat it as `UtilityComputationResult`.
- `DAUSAuditRecord` remains as the concrete audit record and is exported as
  `AuditRecord`.
- `measured_shuyuan`, `adjusted_shuyuan`, and
  `DAUS_MODE_ADJUSTED_SHUYUAN` are deprecated compatibility aliases only.
  New Core code must use `measured_contribution_units`, `adjusted_utility`,
  and `DAUS_MODE_ADJUSTED_UTILITY`.

Project adapters in `src/daus_adapters/` may map:

```text
Shuyuan/project evidence -> DAUS Core input
DAUS Core result -> allocation-ready project input
```

The intended dependency direction is:

```text
quality_assessment
-> shuyuan_metering
-> daus_adapters
-> daus
-> daus_adapters
-> allocation
-> reporting
-> demo_ui
```

Module relationship:

- `quality_assessment` produces explicit quality scores, quality factors, and
  assumptions. Project adapters may convert public quality-related values into
  DAUS contribution evidence, but DAUS Core must not read quality internals.
- `shuyuan_metering` produces measured Shuyuan values using the canonical
  formula `base_shuyuan * scenario_coefficient * quality_adjustment_factor`.
  Project adapters may consume those public Shuyuan values as contribution
  evidence.
- `daus` turns participant contribution evidence into adjusted utility, DAUS
  contribution attribution, contribution share, and audit records.
- `allocation` consumes prepared public contribution scores from project
  adapters and applies
  simulation schemes, contract constraints, role-pool ratios, and manual
  confirmation rules. Allocation must not recompute DAUS.
- `reporting` renders supplied public result objects. It may explain DAUS
  results but must not recalculate DAUS, allocation, quality scoring, or
  Shuyuan metering.
- `demo_ui` presents the chain to stakeholders and must clearly distinguish
  simulated contribution from measured contribution.

## Core Inputs

Each DAUS contribution input represents one participant's standardized
contribution evidence for a scenario.

Required MVP fields:

- `subject`
- `measured_contribution_units`
- `adjustment_signals`
- `context_factor`
- optional `model_contribution_score`
- optional `expert_score`
- `contribution_source_type`
- `confidence_level`
- `evidence`

Allowed `contribution_source_type` values:

- `measured_data`
- `expert_estimate`
- `contract_agreement`
- `simulation`

Source type is provenance. It must not be used as a hidden multiplier or score
boost.

`adjustment_signals` are standardized, already-prepared contribution signals.
Core does not know the upstream quality framework, Shuyuan formula, medical
scene, or source organization type. Those are adapter concerns.

For dataValueAllocation compatibility, deprecated aliases may still expose the
old field name `measured_shuyuan`. New Core callers should use
`measured_contribution_units`.

## Core Outputs

DAUS outputs:

- participant vectors with adjusted utility and factor details;
- `daus_score` for each participant;
- normalized contribution share for each participant;
- whether Shapley/marginal contribution calculation was used;
- the selected contribution algorithm strategy, currently `legacy` or
  `md_dshap`;
- when `md_dshap` is supplied, the maintained participant-by-task contribution
  matrix summary, aggregated contribution values, cache/update diagnostics, and
  audit records;
- whether the basis is measured, expert-estimated, contract-agreed, or
  simulated;
- assumptions;
- audit records with source type, confidence, config, and evidence.

The output is negotiation and simulation support. It is not a final price
decision and not a signed revenue contract.

## Core Flow

1. Validate participant inputs and reject duplicates.
2. Validate non-negative contribution units and positive factors.
3. Convert public score fields into deterministic factors.
4. Calculate each participant's adjusted utility.
5. Build the data-asset coalition `S`.
6. Calculate coalition utility using the DAUS utility function.
7. If `algorithm_strategy = md_dshap` and Shapley is enabled, consume explicit
   task-level utility evidence and maintain a participant-by-task Shapley
   matrix.
8. If model/field contribution data is available and Shapley is enabled under
   the legacy strategy, compute marginal contribution over the DAUS utility
   function.
9. Otherwise use deterministic adjusted-utility contribution mode and mark the
   result as simulation/expert-supported where appropriate.
10. Normalize DAUS scores into contribution shares.
11. Emit audit records and assumptions.

For dataValueAllocation compatibility, deprecated aliases may still expose the
old field name `adjusted_shuyuan`. New Core callers should use
`adjusted_utility`.

## MVP Formula

Participant adjusted utility:

```text
adjusted_utility_i =
  measured_contribution_units_i
  * quality_factor_i
  * scenario_factor_i
  * coverage_factor_i
  * scarcity_factor_i
  * sample_factor_i
```

MVP score-to-factor policy:

```text
factor = score / 100
```

Scores must be in `[0, 100]`. `scenario_factor` must be positive.
`measured_contribution_units` must be non-negative.

Coalition utility:

```text
utility(S) =
  sum(adjusted_utility_i for i in S)
  * (1 + optional_interaction_bonus(S))
  - optional_risk_penalty(S)
```

In the MVP, `optional_interaction_bonus(S)` and
`optional_risk_penalty(S)` are explicit extension hooks and default to `0`.
They must not read metadata as a hidden scoring channel.

## Shapley In DAUS

Shapley is placed in the DAUS contribution-utility layer. It is a way to turn
coalition marginal contribution into contribution weights.

Shapley in DAUS is not the final revenue allocation layer. A downstream
business allocation layer may consume DAUS output together with contract
constraints, role-pool ratios, negotiation, authorization scope, manual
confirmation, and audit records.

DAUS may use Shapley only when field/model contribution evidence is present.
When that evidence is absent, DAUS must not fabricate a Shapley result. It may
  produce a deterministic adjusted-utility contribution result and mark the basis
as expert estimate, contract agreement, or simulation.

## Dynamic Shapley Matrix Strategy

The `md_dshap` strategy is a D-Shap-inspired exact-local matrix +
affected-block update implementation of the Medical Data Unit Dynamic Shapley
Matrix adapter over the domain-neutral DAUS Core. Core names remain generic:
`DynamicShapleyTask`, `ShapleyContributionMatrix`, `DynamicShapleyResult`, and
`DynamicShapleyCache`.

The strategy consumes explicit task-level utility values and writes a matrix:

```text
participant_or_data_unit x task -> Shapley contribution
```

Each task declares its local participant support. Exact Shapley is computed only
inside that support set, then assembled into the full matrix with zero values
for unsupported participants. Task weights aggregate matrix columns into the
prepared marginal contribution mapping consumed by allocation simulation.

The current MVP does not implement task interpolation, self-valuation, model
training, model-induced distance, or external model calls. It uses auditable
exact-local matrix maintenance, cache reuse, and affected-column updates only.
Exact-local support is capped per task to avoid unbounded coalition
enumeration; larger local games are rejected instead of being enumerated
silently.

If `algorithm_strategy = md_dshap` is selected but task-level utility evidence
is missing, DAUS returns input-insufficient / `not_applicable`. It must not
derive a dynamic Shapley matrix from participant-level `model_utility_score`,
metadata, source type, quality score, or frontend state.

## With Model Contribution Data

When model or field contribution data is supplied:

- the input must expose `model_contribution_score` or equivalent prepared
  contribution evidence;
- DAUS may compute marginal contribution against the DAUS utility function;
- the result must set `used_shapley = true`;
- the result must preserve source type, confidence level, evidence, and
  assumptions.

The MVP utility function is additive unless a future approved phase supplies
documented interaction or risk functions. In the additive special case, Shapley
values equal each participant's individual utility contribution. This equality
is a special case, not the full DAUS definition.

## Without Real Model Contribution Data

When real model contribution evidence is not available:

- DAUS may use `expert_estimate`, `contract_agreement`, or `simulation` inputs;
- the result must set `used_shapley = false`;
- the result must explicitly say it is not measured model contribution;
- reports and UI must not present the result as measured Shapley output.

This is not deceptive because the result carries its evidence basis, source
type, confidence, and assumptions. Simulated contribution is acceptable for
business explanation only when it is labelled as simulated.

## Shuyuan Adapter Boundary

Shuyuan is an upstream project-specific measurement unit. It is not an
intrinsic DAUS Core concept.

The Shuyuan adapter maps:

```text
measured Shuyuan / quality factor / scenario coefficient / project evidence
-> ContributionSubject
-> ContributionSignal
-> UtilityComputationInput
```

The allocation adapter maps:

```text
UtilityComputationResult
-> allocation-ready project contribution input
```

DAUS Core itself does not compute final distribution, pricing, contract
constraints, or confirmation decisions. Downstream project layers may consume
`UtilityComputationResult` through an adapter and decide how to use the
contribution shares.

## Audit Fields

Each DAUS audit record should include:

- `event_type`
- `participant_id`, when applicable;
- `source_type`;
- `confidence_level`;
- `config`;
- `assumptions`;
- `evidence`;
- `message`.

Audit records support review and negotiation. They are not legal
certification.

## MVP Non-Goals

DAUS MVP does not implement:

- pricing;
- MAR or compliance-cap logic;
- database persistence;
- authentication;
- production API integration;
- real hospital integration;
- real patient data processing;
- legal certification;
- complex interaction models;
- hidden metadata scoring;
- final signed contract allocation.

## Legacy Compatibility

The canonical implementation is `src/daus/`.

`src/shuyuan_metering/daus.py` is legacy compatibility only. It exists so older
imports can continue to resolve while callers migrate to `src.daus` or `daus`
plus `src.daus_adapters`. The legacy surface must not contain independent DAUS
calculation logic. Any supported compatibility function must convert old input
objects through project adapters and delegate to `calculate_daus()` or
`daus_adapters.daus_to_allocation.daus_result_to_contribution_input_batch()`.

No new DAUS feature, scoring formula, Shapley behavior, or allocation adapter
logic should be added to `src/shuyuan_metering/daus.py`.
