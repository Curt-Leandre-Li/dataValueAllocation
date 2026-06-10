# AGENTS.md

## Repository

This repository is `dataValueAllocation`.

Project goal:
Build a medical data value allocation MVP. The current engineering focus is to
align the repository with the authoritative Shuyuan PRD, convert medical fields
into auditable Shuyuan contribution signals, and feed those signals into
allocation simulation and reporting without hiding scoring logic.

## Source authority

The PRD is the highest source of truth for product requirements. Before C3 or
later work, read these files first:

```text
docs/source_materials/shuyuan_prd_v1_authoritative_en.md
docs/source_materials/data_asset_quality_requirements_authoritative_en.md
docs/source_materials/authoritative_sources_README.md
docs/prd_consistency_audit_c3.md
```

If a working English markdown file conflicts with an original Chinese source,
the original Chinese source under `/Users/apple/Desktop/summerIntern` wins.

Old repo summaries and phase notes are not authoritative. Tests may encode
stale assumptions and cannot override the PRD. AGENTS.md is an implementation
guardrail, not a product authority above the PRD.

## Current implemented scope

The current stable implementation includes:

- `src/shuyuan_metering/`: canonical package for Shuyuan metering contracts,
  the PRD formula, participant-level aggregation, and adapter output into
  allocation inputs.
- `src/daus/`: domain-neutral Data Asset Utility Shapley contracts and
  deterministic contribution-attribution support.
- `src/daus_adapters/`: project adapters that map Shuyuan/project evidence into
  DAUS Core inputs and map DAUS Core results into allocation-ready inputs.
- `src/allocation/`: prepared allocation contracts, participant resolution,
  model utility construction, conditional simulation, Shapley backend support,
  and allocation result contracts.
- `src/quality_assessment/`: quality assessment contracts and scoring aligned
  with the quality source.
- `src/reporting/`: local MVP-facing artifacts built from public result objects.
- `src/demo_api/`: local-only demo API wrapper around existing allocation
  simulation contracts for `demo_ui/`; it is not a production API or deployment
  entrypoint.
- `demo_ui/`: presentation-only local demo UI for stakeholder discussion.

Stable path:

```text
ContributionInputBatch
  -> AllocationPipeline.run()
  -> participant resolver
  -> utility function builder
  -> Shapley-style allocator
  -> AllocationResult
```

Stable packages:

```text
src/shuyuan_metering/
src/daus/
src/daus_adapters/
src/allocation/
src/quality_assessment/
src/reporting/
src/demo_api/
```

Do not break the current allocation contract.

## Current allowed scope

Allowed implementation areas:

```text
src/shuyuan_metering/
src/daus/
src/daus_adapters/
src/allocation/
src/quality_assessment/
src/reporting/
demo_ui/
tests/test_allocation*.py
tests/test_shapley_allocator.py
tests/test_shuyuan*.py
tests/test_daus*.py
tests/test_quality_assessment*.py
tests/test_reporting*.py
tests/test_demo_api*.py
tests/test_demo_ui_contract.py
docs/allocation*.md
docs/presentation/*.md
docs/shuyuan*.md
docs/daus*.md
docs/quality_assessment*.md
docs/reporting*.md
```

Allowed purpose:

prepared allocation input contracts
participant resolution from prepared contribution inputs
additive model utility construction from model_utility_score
exact Shapley allocation using the existing allocator backend
canonical Shuyuan metering using base Shuyuan, scenario coefficient, and quality adjustment factor
domain-neutral DAUS contribution attribution from public contribution evidence
project adapter mapping from Shuyuan/project evidence into DAUS Core
project adapter mapping from DAUS Core results into allocation contribution inputs
medical field Shuyuan representation
deterministic rule-based Shuyuan metering
participant-level Shuyuan aggregation
conversion into existing allocation contribution inputs
quality assessment from the seven primary and seventeen secondary indicators
local reporting artifacts from public AllocationResult outputs
local standard-library demo API wrapping existing allocation simulation outputs
presentation-only demo UI for stakeholder discussion
tests and concise documentation

## Explicitly forbidden scope

Do not implement unless explicitly requested:

frontend
production pricing engine
valuation
user-facing asset packages
money calculation
database
authentication
deployment
external APIs
LLM calls
BERT or heavyweight ML
MAR or compliance-cap logic
new allocation engines
ingestion pipeline expansion
accounting
securitization
crypto or digital-asset issuance
unsupported legal certification

Exception: `demo_ui/` may contain a React + TypeScript presentation-only local
demo UI, and `src/demo_api/` may contain a standard-library local demo API that
wraps existing allocation simulation outputs for that UI. Production frontend
and production API code remain forbidden, including `frontend/`,
`app/frontend/`, external API calls, backend upload parsing, database
persistence, authentication, deployment, production pricing engines, valuation
engines, MAR/compliance-cap logic, BERT, LLM, or ingestion expansion.

PRD-required `计价说明` / value calculation support is not forbidden. It must be
kept separate from a production pricing engine, accounting, securitization,
crypto or digital-asset issuance, and unsupported legal certification.

## Coding rules

Do not write repetitive code.
Do not write anti-logic code.
Do not add fake fallbacks.
Do not add duplicated validators.
Do not hide scoring logic inside metadata.
Do not hardcode demo-specific hospital names, disease names, file names, or column names.
Do not bypass existing allocation contracts.
Do not add quality_score, quality_weight, or qualityweight to public allocation inputs.
Prefer small explicit modules with tests.
Prefer deleting or simplifying incorrect code over adding wrappers.
Keep rule logic deterministic and explainable.
Customer-facing demo UI copy must avoid developer-style identifiers,
snake_case, underscore-heavy labels, and code-style typography except inside
artifact previews or technical appendix sections.
The product terminology is Shuyuan / 数元. Do not introduce legacy product
terminology in code, docs, tests, or UI labels.

## Allocation module target

Allocation starts from prepared contribution inputs. It does not parse uploads,
infer schemas, generate reports, calculate pricing, perform valuation, or apply
MAR/compliance-cap logic.

Current allocation components:

```text
src/allocation/
  contribution_inputs.py
  participant_resolver.py
  utility_function.py
  shapley_allocator.py
  allocation_pipeline.py
  allocation_result.py
```

Required allocation behavior:

- `ParticipantInputResolver` resolves participants directly from prepared inputs.
- `ModelUtilityFunctionBuilder` builds coalition utility only from `model_utility_score`.
- `ShapleyAllocator` implements the existing Shapley backend; it is not a new engine.
- Metadata may be passed for traceability or resolver context, but it must not alter scoring.
- Raw contribution totals less than or equal to zero must not fall back to hidden equal-split logic.
- Per PRD and DAUS design, Shapley/marginal contribution calculation belongs in
  the DAUS contribution-utility layer when field/model contribution evidence is
  present. Allocation consumes prepared public contribution weights and applies
  simulation schemes, contract constraints, role-pool ratios, and manual
  confirmation boundaries.
- Shapley is not an unconditional final contract split.
- Missing field-level model contribution estimate inputs must produce
  input-insufficient / `not_applicable` behavior.
- Shapley must not fabricate results from generic participant-level utility
  scores.

## Shuyuan metering module target

The canonical implementation package path is:

```text
src/shuyuan_metering/
```

Recommended canonical structure:

```text
src/shuyuan_metering/
  __init__.py
  schemas.py
  rules.py
  aggregator.py
  adapter.py
```

schemas.py

Define immutable or simple typed data structures for the PRD Shuyuan metering
formula, including standard fields, base Shuyuan mappings, scenario
coefficients, quality adjustment factors, measurement inputs, measurement
results, and participant contribution aggregation.

Required Shuyuan metering fields:

standard field code/name
raw field name
medical domain
participant id
sample count
base Shuyuan
scenario coefficient
quality adjustment factor
assumptions
source_type
evidence_level

Canonical formula:

```text
measured_shuyuan_cost = base_shuyuan * scenario_coefficient * quality_adjustment_factor
```

Base Shuyuan must be nonnegative. Scenario coefficient and quality adjustment
factor must be positive. Compliance risk must not be used as a pricing
multiplier.

rules.py

Implement deterministic rule-based metering and compatibility rules. Rules must
be generic and keyword/category based. They must not depend on one demo file or
one hospital.

aggregator.py

Aggregate measured Shuyuan results per participant.

Expected output:

participant_id
participant_display_name if available
total measured Shuyuan cost
sample count
feature count
model utility / contribution signal

Metadata may be preserved for debugging, but metadata must not secretly alter scores.

adapter.py

Provide a conversion path into the existing allocation module.

The adapter may create:

ParticipantContributionInput
ContributionInputBatch

It must not modify the allocation algorithm.

## DAUS module target

The canonical Data Asset Utility Shapley package path is:

```text
src/daus/
```

DAUS is split into a domain-neutral Core and project adapters:

```text
DAUS Core:
Contribution Evidence
-> Utility Calculation
-> Optional Shapley Marginal Contribution
-> Contribution Share
-> Audit Record

Project adapters:
Shuyuan/project evidence -> DAUS Core
DAUS Core -> allocation-ready project input
```

DAUS Core must not depend on `shuyuan_metering`, `allocation`, `reporting`,
`demo_ui`, medical scenes, hospital participants, or other project semantics.
It consumes public contribution evidence and produces participant utility
scores, contribution shares, and audit records. It may use Shapley/marginal
contribution logic only as a contribution-utility calculation when explicit
field/model contribution evidence is available. Without that evidence, DAUS may
use expert/rule/simulation inputs only when the result is clearly labelled as
simulation or estimate.

Project adapter code belongs under:

```text
src/daus_adapters/
```

Adapters may depend on project contracts such as Shuyuan metering and
allocation inputs. DAUS Core must not import those project packages at import
time.

`src/shuyuan_metering/daus.py` is a deprecated compatibility surface only. It
may translate old objects through `src/daus_adapters/` and delegate to
`src/daus/`, but no new DAUS formula, scoring rule, Shapley behavior, or
adapter logic should be added there.

DAUS must not implement pricing, MAR, database persistence, authentication,
production API integration, legal certification, or hidden metadata scoring.
It must not present simulated contribution as measured contribution.

Allocation contract constraints

The public allocation input contract must not expose:

quality_score
quality_weight
qualityweight

Quality assessment may feed the Shuyuan quality adjustment factor as an
explicit upstream metering output. It must not be hidden in allocation metadata
or added as `quality_score`, `quality_weight`, or `qualityweight` to public
allocation inputs unless the allocation contract is explicitly changed.

Allocation inputs should remain limited to:

participant_id
participant_display_name
sample_count
feature_count
model_utility_score or equivalent contribution signal
metadata
constraints

## Reporting module target

Reporting starts from the public `AllocationResult` only. It writes local
MVP-facing artifacts and must not read allocation internals, contribution input
batches, ingestion state, pricing, valuation, MAR/compliance-cap logic,
database state, deployment state, or frontend state.

Required reporting artifacts:

```text
metrics.json
run_summary.json
source_level_allocation.csv
demo_summary_report.md
```

Reporting must not generate `mar_adjustment.csv`.

## Demo UI target

The demo UI under `demo_ui/` is a presentation surface for non-technical
business stakeholders. It may call only the local demo API under
`src/demo_api/` for allocation simulation results. It may keep client-side
helpers for request assembly and formatting, but must not duplicate backend
business formulas as the core result source. It must not parse uploads, call
external APIs, persist data, implement production pricing engines, valuation
engines, MAR/compliance-cap logic, BERT, LLM, or production frontend behavior.

The main customer-facing UI must use clear Chinese business wording rather than
Python class names, module names, raw artifact keys, or underscore-heavy labels.
Technical identifiers may appear only in artifact preview or appendix sections.

## Tests required

Add tests covering:

allocation contracts remain stable
participant IDs are required and unique
model_utility_score drives additive utility
metadata does not affect allocation output
Shapley raw contributions, normalized shares, and allocated amounts are correct
Shuyuan weights are deterministic
oncology gives tumor gene mutation fields higher weight than routine blood fields
scarcity increases final Shuyuan weight
infectious disease or general clinical gives routine lab fields reasonable weight
participant-level aggregation works
generated contribution inputs are compatible with AllocationPipeline
metadata does not affect scores as a hidden scoring channel
reporting artifacts are deterministic and consume only AllocationResult
no pricing, valuation, frontend, database, auth, deployment, MAR, external API, BERT, or LLM imports are introduced

Preferred test files:

tests/test_allocation_contracts.py
tests/test_allocation_default_components.py
tests/test_shapley_allocator.py
tests/test_shuyuan_metering_rules.py
tests/test_shuyuan_metering_aggregation.py
tests/test_shuyuan_metering_allocation_adapter.py
tests/test_reporting_artifacts.py
tests/test_demo_api_allocation.py

## Documentation required

Keep concise markdown documentation for:

```text
docs/allocation_mvp_contracts.md
docs/shuyuan_metering_contract.md
docs/reporting_contract.md
docs/presentation/*.md
```

Documentation must explain:

Shuyuan weighting is not pricing
Shuyuan weighting prepares contribution signals for allocation
pricing and valuation are future modules
rules are deterministic and auditable
the module feeds the existing allocation pipeline
allocation consumes prepared inputs, not raw uploads
metadata is not a scoring channel
reporting consumes public AllocationResult only

## Commands

Before editing, inspect state:

git status --short
git log --oneline -3

After implementation, run:

PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q
git diff --check

If rg is unavailable, use grep -RInE.

Boundary search command:

grep -RInE "pricing|valuation|frontend|database|auth|deployment|MAR|mar_cap|mar_adjustment|external API|BERT|LLM" src tests docs --exclude-dir=.git --exclude-dir=.pytest_cache

## Git policy

Do not commit automatically unless explicitly asked.

Never push automatically.

Return before completion:

execution plan
changed files
module structure
exact test output
final git status
whether Shuyuan weighting can feed AllocationPipeline
whether plugins or subagents were used
## Plugin and subagent policy

Plugins may be used only for:

repository search
official documentation lookup
test execution
static inspection

Plugins must not be used for:

deployment
database creation
external API integration
secret handling
cloud resource creation
package publishing

Subagents may be used only if explicitly requested in the task prompt. If used, the main agent must wait for all subagents and return a consolidated summary.
Any implementation must return the exact test command(s) run and the complete test output. Do not claim the task is complete if tests were not run.

# Permanent Safety and Architecture Review Protocol

These rules apply to every Codex agent, subagent, and phase.

## 1. Mandatory reading before work

Before modifying files, every agent must read:

1. AGENTS.md
2. docs/source_materials/README.md
3. docs/source_materials/shuyuan_prd_v1_authoritative_en.md
4. docs/source_materials/data_asset_quality_requirements_authoritative_en.md
5. docs/source_materials/authoritative_sources_README.md
6. docs/codex_refactor_plan.md
7. The source files and tests directly related to the current phase

No agent may rely only on the prompt or chat history.

## 2. Safety-first rules

Agents must not:

1. delete untracked files;
2. run git reset, git clean, force push, or destructive checkout commands;
3. install new dependencies without explicit approval;
4. modify package files or lock files unless the current phase explicitly allows it;
5. read, generate, or fabricate real patient data;
6. introduce real hospital integration, production API integration, database persistence, authentication, MAR, accounting, blockchain, or digital-asset issuance unless explicitly assigned;
7. hide errors with broad except blocks;
8. hardcode expected outputs just to pass tests;
9. silently broaden scope;
10. overwrite user work.

If any of these appears necessary, stop and report.

## 3. Logic correctness invariants

Every implementation phase must check the relevant invariants before reporting success.

Shuyuan metering invariants:

1. measured_shuyuan_cost = base_shuyuan × scenario_coefficient × quality_adjustment_factor
2. base_shuyuan must be nonnegative.
3. scenario_coefficient must be positive.
4. quality_adjustment_factor must be positive.
5. compliance risk must not be used as a pricing multiplier.
6. assumptions, source_type, and evidence_level must be explicit.

Quality assessment invariants:

1. primary dimensions must be the seven configured dimensions.
2. secondary indicators must be the seventeen configured indicators.
3. scores must be within [0, 100].
4. weights must sum to 1 at each level.
5. quality factor thresholds must be deterministic.
6. compliance status must not silently change the price factor.

Allocation invariants:

1. total allocated amount must equal the distributable pool, subject only to explicit rounding policy.
2. allocation must not read metadata as a hidden scoring channel.
3. Shapley must return not_applicable when required marginal contribution inputs are missing.
4. no hidden equal split is allowed when total contribution is zero or invalid.
5. contract ratios must be configurable, not hardcoded.
6. manual adjustment, if implemented, must record reason, amount, and approver.

Reporting invariants:

1. reporting must consume only public result objects.
2. reporting must not import allocator internals.
3. reporting must not recompute allocation.
4. reporting must not generate MAR artifacts.
5. reports must disclose assumptions and demo/simulated data status.

Demo UI invariants:

1. user-facing copy must use 数元/Shuyuan and avoid legacy product terminology.
2. demo data must be marked simulated/demo.
3. UI must not claim real patient or real hospital data.
4. React components must not duplicate backend business formulas.
5. display helpers must be centralized.
6. Shapley not_applicable must be shown honestly instead of fabricating a result.

## 4. Anti-spaghetti architecture rules

Agents must preserve this dependency direction:

quality_assessment
-> shuyuan_metering
-> daus
-> allocation
-> reporting
-> demo_ui

Rules:

1. No circular imports.
2. No duplicate implementation of the same formula in multiple modules.
3. No large compatibility layers.
4. Compatibility shims must be small, documented, and deprecated.
5. No new engine/module unless the current phase explicitly requires it.
6. No mixing UI, reporting, allocation, quality, and metering logic in one file.
7. No magic numbers scattered across components; use named constants or config.
8. No “temporary” helper pileups without a removal plan.
9. No broad adapter chains that hide data shape changes.
10. Prefer deleting or replacing obsolete code over layering patches, but never delete user work without approval.

## 5. Mandatory self-review after every phase

Before reporting completion, every agent must perform a self-review and include the result in its final report.

Required self-review checklist:

1. Scope check:

   * Did I modify only allowed files?
   * Did I avoid unrelated cleanup?
   * Did I avoid deleting untracked files?

2. Logic check:

   * Which domain invariants apply?
   * How did I verify them?
   * Are there edge cases for zero, missing, invalid, or negative inputs?

3. Architecture check:

   * Did I preserve dependency direction?
   * Did I avoid duplicate formulas?
   * Did I avoid circular imports?
   * Did I avoid bloated compatibility layers?

4. Test check:

   * Which tests did I run?
   * Which tests did I not run, and why?
   * Did any validation command fail first and then pass after fixes?

5. Diff check:

   * What changed?
   * Are any changes risky?
   * Are any files unexpectedly modified?

6. Residual risk:

   * What is still uncertain?
   * What needs human review?

## 6. Required validation commands

Every phase must run, at minimum:

* git status --short
* git diff --stat
* git diff --check

Implementation phases must also run the narrow tests for their changed module.

If available and relevant, run:

* python -m compileall src
* targeted pytest commands
* npm --prefix demo_ui run build
* npm --prefix demo_ui run lint || true

Do not run broad tests or builds unless the current phase explicitly allows it.

## 7. Stop conditions

Stop immediately and report if:

1. a required source material is missing;
2. a validation command requires installing dependencies;
3. the fix requires files outside the current phase scope;
4. product logic is ambiguous;
5. there is risk of overwriting user work;
6. generated artifacts appear unexpectedly;
7. package or lock files need modification without approval;
8. subagents need to edit the same file;
9. hidden scoring or fabricated outputs would be required to pass tests;
10. the implementation would create duplicated business logic or circular dependencies.

## 8. Subagent rules

Subagents must follow this AGENTS.md file.

Each subagent must have:

1. one responsibility;
2. an explicit file whitelist;
3. forbidden files;
4. validation commands;
5. pass criteria;
6. stop conditions.

Subagents must not modify shared files unless explicitly assigned.

Shared files owned by the orchestrator:

1. AGENTS.md
2. docs/codex_refactor_plan.md
3. docs/source_materials/
4. package files
5. lock files
6. global tests
7. root README

## 9. Final report format

Every phase report must include:

1. phase name;
2. changed files;
3. validation commands and results;
4. self-review checklist result;
5. remaining risks;
6. whether the phase passed;
7. whether it is safe to continue to the next phase.
