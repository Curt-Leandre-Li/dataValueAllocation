# Shuyuan Metering Contract

`src/shuyuan_metering/` is the canonical backend package for preparing Shuyuan
contribution signals for allocation.

## Canonical Formula

Phase 2 implements the MVP metering formula:

```text
measured_shuyuan_cost = base_shuyuan * scenario_coefficient * quality_adjustment_factor
```

The calculation uses `Decimal` values and does not apply implicit quantization
or float rounding. If a later phase requires rounding, the policy must be
centralized, documented, and tested.

Shuyuan is an internal medical data field value-contribution measurement unit.
It is not a cryptocurrency, security, ownership certificate, digital currency,
or large-language-model text unit.

## Public Contracts

Canonical Phase 2 contracts:

- `StandardMedicalField`
- `BaseShuyuanMapping`
- `ScenarioCoefficient`
- `QualityAdjustmentFactor`
- `ShuyuanMeasurementInput`
- `ShuyuanMeasurementResult`

Canonical functions:

- `measure_shuyuan()`
- `measure_shuyuan_batch()`
- `aggregate_measurement_results()`
- `measurement_results_to_contribution_input_batch()`

Legacy compatibility helpers from earlier DAUS exploration may remain importable
temporarily, but the canonical DAUS package is `src/daus/`.

`ShuyuanMeasurementResult` exposes the measured cost plus audit fields:
assumptions, base mapping rationale/configurer/evidence level, scenario source
type, quality factor source type, and quality policy code.

## Validation Rules

- `base_shuyuan` must be non-negative.
- `scenario_coefficient` must be positive (`> 0`). The Shuyuan metering
  contract does not impose a product-range cap; scenario governance may define
  recommended ranges outside this schema.
- `quality_adjustment_factor` must be positive.
- `total_quality_score`, when supplied, must be within `[0, 100]`.
- Standard field code must match the base mapping and scenario coefficient.
- Rationale, configured-by, source-type, evidence-level, policy, and
  assumptions must be explicit.
- Invalid `Decimal` values fail fast with clear validation errors.
- Compliance risk must not be used as a pricing multiplier.

## Adapter Boundary

The adapter converts measured Shuyuan results into the existing allocation
contract:

- `ParticipantContributionInput`
- `ContributionInputBatch`

The explicit allocation contribution value is the summed
`measured_shuyuan_cost`, passed to allocation as `model_utility_score` because
that is the existing stable allocation input field. Metadata remains trace
context only and must not be used as a hidden scoring channel.

## DAUS Boundary

Canonical DAUS now lives in `src/daus/`, not inside Shuyuan metering. The file
`src/shuyuan_metering/daus.py` is legacy compatibility only and must not receive
new DAUS logic. Shuyuan metering owns field-level Shuyuan measurement and
participant aggregation. DAUS owns participant contribution-utility scoring,
adjusted Shuyuan, DAUS score, contribution share, source type, confidence,
assumptions, and audit records.

DAUS may consume public Shuyuan measurement or aggregation outputs. Shuyuan
metering must not recompute DAUS. The legacy compatibility file may import
`src/daus/` only to translate old objects and delegate to canonical functions.
Allocation consumes prepared DAUS or other public contribution scores through
`ParticipantContributionInput`.

Shapley/marginal contribution calculation belongs in DAUS when field/model
contribution evidence exists. Allocation still applies simulation schemes,
contract constraints, role-pool ratios, manual confirmation boundaries, and
audit disclosure.

Allocation algorithms, reporting computation, demo UI behavior, persistence,
external integrations, MAR logic, and production pricing remain outside the
Shuyuan metering contract.

## Legacy Helper Status

The former compatibility package has been removed. `src/shuyuan_metering/` is
the only metering package. The old Phase 1b
`clinical_value_weight * model_contribution_weight * scarcity_weight` behavior is
kept only behind deprecated Shuyuan-named helpers. It is not the canonical MVP
metering formula.

Full seven-dimension quality assessment is Phase 3. Phase 2 only accepts an
explicit `QualityAdjustmentFactor` supplied by an approved rule check, expert
estimate, or demo fixture.
