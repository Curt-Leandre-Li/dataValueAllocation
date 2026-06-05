# AGENTS.md

## Repository

This repository is `dataValueAllocation`.

Project goal:
Build a medical data value allocation MVP. The current engineering focus is to convert medical data fields into deterministic token weights, aggregate those weights into participant-level contribution signals, and feed those signals into the allocation pipeline.

## Current implemented scope

The current stable implementation includes:

- `src/allocation/`: prepared allocation contracts, participant resolution, model utility construction, Shapley allocation, and allocation result contracts.
- `src/token_weighting/`: medical field token representation, deterministic rule-based token weighting, participant-level aggregation, and adapter output into allocation inputs.
- `src/reporting/`: local MVP-facing artifacts built from public allocation results.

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
src/allocation/
src/token_weighting/
src/reporting/
```

Do not break the current allocation contract.

## Current allowed scope

Allowed implementation areas:

```text
src/allocation/
src/token_weighting/
src/reporting/
tests/test_allocation*.py
tests/test_shapley_allocator.py
tests/test_token_weighting*.py
tests/test_reporting*.py
docs/allocation*.md
docs/presentation/*.md
docs/token_weighting*.md
docs/reporting*.md
```

Allowed purpose:

prepared allocation input contracts
participant resolution from prepared contribution inputs
additive model utility construction from model_utility_score
exact Shapley allocation using the existing allocator backend
medical field token representation
deterministic rule-based token weighting
participant-level token weight aggregation
conversion into existing allocation contribution inputs
local reporting artifacts from public AllocationResult outputs
tests and concise documentation

## Explicitly forbidden scope

Do not implement unless explicitly requested:

frontend
pricing
valuation
user token packages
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

## Token weighting module target

Create a lightweight module under:

src/token_weighting/

Recommended structure:

src/token_weighting/
  __init__.py
  schemas.py
  rules.py
  aggregator.py
  adapter.py

Responsibilities:

schemas.py

Define immutable or simple typed data structures for:

MedicalFieldToken
TokenWeightFactors
WeightedMedicalToken
ParticipantTokenContribution

Required token fields:

token_id
canonical_name
raw_field_name
medical_domain
participant_id
sample_count
metadata

Required weight factors:

clinical_value_weight
model_contribution_weight
scarcity_weight

Formula:

token_weight = clinical_value_weight * model_contribution_weight * scarcity_weight

No money pricing is allowed.

rules.py

Implement deterministic rule-based weighting.

Supported scenarios:

oncology
infectious_disease
general_clinical

Generic rule expectations:

tumor gene mutation fields should weigh higher in oncology
routine blood or routine lab fields should weigh higher in infectious disease or general clinical than in oncology
rare disease or rare field indicators should increase scarcity weight

Rules must be generic and keyword/category based. They must not depend on one demo file or one hospital.

aggregator.py

Aggregate weighted tokens per participant.

Expected output:

participant_id
participant_display_name if available
total token weight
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

Allocation contract constraints

The public allocation input contract must not expose:

quality_score
quality_weight
qualityweight

Quality assessment may exist later as upstream governance/readiness information, but it is not a direct allocation weight in the current implementation.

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

## Tests required

Add tests covering:

allocation contracts remain stable
participant IDs are required and unique
model_utility_score drives additive utility
metadata does not affect allocation output
Shapley raw contributions, normalized shares, and allocated amounts are correct
token weights are deterministic
oncology gives tumor gene mutation fields higher weight than routine blood fields
scarcity increases final token weight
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
tests/test_token_weighting_rules.py
tests/test_token_weighting_aggregation.py
tests/test_token_weighting_allocation_adapter.py
tests/test_reporting_artifacts.py

## Documentation required

Keep concise markdown documentation for:

```text
docs/allocation_mvp_contracts.md
docs/token_weighting_contract.md
docs/reporting_contract.md
docs/presentation/*.md
```

Documentation must explain:

token weighting is not token pricing
token weighting prepares contribution signals for allocation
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
whether token weighting can feed AllocationPipeline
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
