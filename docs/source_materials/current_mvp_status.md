SUPERSEDED / NON-AUTHORITATIVE:
This document is retained for history only. Use:
docs/source_materials/shuyuan_prd_v1_authoritative_en.md
docs/source_materials/data_asset_quality_requirements_authoritative_en.md
and the original source files under /Users/apple/Desktop/summerIntern.

# Current MVP Status

Snapshot date: 2026-06-06.

Previous ready-for-PR or PR-readiness status is superseded. Current status:
PRD source reset complete; PRD consistency remediation in progress.

The repo is not yet PRD-consistent. Do not open a PR yet.

## Current Validation

This file records only validation known for the current C3 reset. If a future
turn does not run pytest, do not claim it was run in that future turn.

Current C3 bootstrap validation:

- generated authoritative markdown files exist;
- required PRD formula, Shapley, `not_applicable`, and quality-indicator greps
  passed;
- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q` passed with 130 tests and
  10 expected deprecation warnings after one wording fix in
  `docs/prd_gap_register.md`;
- npm build was not run in this C3 documentation phase.

## Current Worktree Notes

`demo_ui` source exists as untracked files in the current worktree. It is not
yet committed or validated in this C3 phase.

`demo_ui/package.json` exists as an untracked file in this worktree. npm build
must not be claimed as passed unless it is actually run in this worktree and
reported in the current phase result.

Do not modify or delete untracked demo UI files during C3a documentation reset.

## Current Authority

Use these working authority files first:

- `docs/source_materials/shuyuan_prd_v1_authoritative_en.md`
- `docs/source_materials/data_asset_quality_requirements_authoritative_en.md`
- `docs/source_materials/authoritative_sources_README.md`
- `docs/prd_consistency_audit_c3.md`

If any working translation conflicts with the original Chinese source under
`/Users/apple/Desktop/summerIntern`, the original Chinese source wins.
