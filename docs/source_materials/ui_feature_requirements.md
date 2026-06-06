SUPERSEDED / NON-AUTHORITATIVE:
This document is retained for history only. Use:
docs/source_materials/shuyuan_prd_v1_authoritative_en.md
docs/source_materials/data_asset_quality_requirements_authoritative_en.md
and the original source files under /Users/apple/Desktop/summerIntern.

# Shuyuan Demo UI Feature Requirements

This document summarizes the UI-specific source requirements for the Shuyuan
MVP demo.

## Terminology Rule

All user-facing UI copy must use 数元 / Shuyuan terminology. Do not display
Token/token/TOKEN in the product UI. Where the original source says Token
消耗倍率, the implemented UI must display 数元消耗倍率.

## Feature 1: 数元说文解字

The UI should include a concept-explanation module that helps business
stakeholders understand how Shuyuan is decomposed and weighted.

The module should explain:

1. How a specific medical scenario is defined.
2. Which medical factors are involved in that scenario.
3. How the system assigns weights to factors based on a medical
   knowledge/reference system.
4. How each Shuyuan can be interpreted like a Chinese character.

Suggested explanation structure:

- Each Shuyuan is like a "字".
- 构成: scenario and factor composition.
- 拼音与声调: factor attributes and classification.
- 偏旁部首: structural relationships with related factors.
- 可组成词语: real applications in medical scenarios.

Example display fields:

- 数元名称
- 所属场景
- 因子属性
- 关联因子
- 应用场景
- 基础数元
- 场景系数
- 质量调整因子
- 最终数元消耗

## Feature 2: 高质量医疗数元因子权重库

The UI should include a visual factor-weight library.

It should support:

1. Rich content accumulation across medical scenarios.
2. Hierarchical drill-down from scenario to factor to weight.
3. Interactive knowledge-base/database-style presentation.
4. Clear visualization of the 场景 -> 因子 -> 权重 structure.

Content must not be obviously repetitive or fake. If real medical literature is
not embedded in the project, demo data must be explicitly marked as simulated or
demo expert assumptions.

Suggested fields:

- 场景名称
- 因子组
- 字段/因子名称
- 基础数元
- 场景系数
- 质量调整因子
- 权重说明
- evidence_level
- source_type
- is_demo_data

## Feature 3: 数元场景热度图谱

The UI should include a heatmap or ranked bar-chart page for a selected
Shuyuan.

The page should show:

1. The selected Shuyuan.
2. The medical scenarios in which it is used.
3. Invocation/call count per scenario.
4. Ranking from high usage to long-tail usage.
5. 数元消耗倍率 per scenario.
6. Demand intensity.

Visualization guidance:

- Use a horizontal bar chart.
- Y-axis: medical scenarios.
- X-axis: invocation count.
- Each bar should annotate the corresponding 数元消耗倍率.
- Sort scenarios by call count descending.
- The page should feel rich and layered rather than sparse.

## Feature 4: 多方案收益分配对比

The UI should support side-by-side comparison of multiple allocation simulation
schemes.

At minimum, it should support displaying:

1. 加权贡献分方案
2. 合同比例方案
3. Shapley 模拟方案, if applicable

If Shapley inputs are missing, the UI should show that the scheme is not
applicable and explain why, rather than fabricating a result.

## Demo Disclaimer

The UI must clearly state that the displayed data is simulated demo data and
contains no real patient information.
