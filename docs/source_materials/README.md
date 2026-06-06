# Source Materials

This directory contains normalized local reference inputs for future Shuyuan
refactor phases. These files are read-only source references: implementation
phases may read them, cite them, and update planning docs from them, but should
not rewrite source-material content as part of business-code changes.

## Source Priority Order

1. `shuyuan_prd_v1.md`
2. `quality_assessment_requirements.md`
3. `ui_feature_requirements.md`
4. `current_mvp_status.md`

## Authoritative Files

- `shuyuan_prd_v1.md` is the current local Shuyuan product source summary. It
  has priority for terminology, product positioning, Shuyuan definition, and
  product model.
- `quality_assessment_requirements.md` is a populated approved summary. It has
  priority for quality dimensions and scoring.
- `ui_feature_requirements.md` is a populated approved summary. It has priority
  for demo UI feature requirements.
- `current_mvp_status.md` is the current repository status snapshot for
  refactor planning. It is authoritative only for observed repository state, not
  product requirements.

## Missing or Placeholder Files

No source-material files in this directory are currently marked as placeholders.

## Rules

- Source material files are read-only reference inputs for future refactor
  phases.
- The Shuyuan PRD has priority for terminology and product model.
- `quality_assessment_requirements.md` has priority for quality dimensions and
  scoring.
- `ui_feature_requirements.md` has priority for demo UI feature requirements.
- Do not infer requirements beyond these source-material files during
  implementation.
