# Authoritative Sources README

The original Chinese sources under `/Users/apple/Desktop/summerIntern` are the
highest authority for C3 and later PRD-consistency work.

Highest-authority source files:

- `/Users/apple/Desktop/summerIntern/数元——医疗数据资源的科学计量、动态定价、收益分配智能平台.docx`
- `/Users/apple/Desktop/summerIntern/数据资产 质量评估要求.pdf`

Working translation files in this repository:

- `docs/source_materials/shuyuan_prd_v1_authoritative_en.md`
- `docs/source_materials/data_asset_quality_requirements_authoritative_en.md`

If an English working translation conflicts with an original Chinese source,
the original Chinese source wins.

Old repo summaries, old phase notes, `AGENTS.md`, tests, and implementation are
subordinate to the authoritative PRD and quality source. Future agents must read
the authoritative markdown first, then refer back to the original Chinese
source when a product requirement is unclear.

If generated authoritative markdown is missing in a new worktree, regenerate it
from the original sources under `/Users/apple/Desktop/summerIntern` instead of
proceeding from stale summaries.

