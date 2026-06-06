# Source Materials

This directory contains local source references for C3 and later Shuyuan PRD
consistency work.

## Authority Order

1. Original Chinese PRD:
   `/Users/apple/Desktop/summerIntern/数元——医疗数据资源的科学计量、动态定价、收益分配智能平台.docx`
2. Original Chinese quality source:
   `/Users/apple/Desktop/summerIntern/数据资产 质量评估要求.pdf`
3. Working PRD translation:
   `docs/source_materials/shuyuan_prd_v1_authoritative_en.md`
4. Working quality translation:
   `docs/source_materials/data_asset_quality_requirements_authoritative_en.md`

Use `shuyuan_prd_v1_authoritative_en.md` as the working PRD reference. Use
`data_asset_quality_requirements_authoritative_en.md` for quality assessment
requirements.

If a working English translation conflicts with the original Chinese source
files, the original Chinese files win.

## Superseded Material

Old source summaries are superseded and retained for history only:

- `shuyuan_prd_v1.md`
- `quality_assessment_requirements.md`
- `ui_feature_requirements.md`
- `current_mvp_status.md`

Old repo summaries, old phase notes, AGENTS.md, tests, and implementation are
subordinate to the authoritative PRD and quality source. Tests may encode stale
assumptions and cannot override PRD requirements.

## Current Status

The current repo is not yet PRD-consistent. C3 source reset has produced
working authoritative markdown, but C3 remediation is still in progress.

If generated authoritative markdown is missing in a new worktree, regenerate it
from the original files under `/Users/apple/Desktop/summerIntern` instead of
using stale summaries as authority.
