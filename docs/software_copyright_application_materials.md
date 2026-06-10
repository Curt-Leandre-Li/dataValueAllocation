# 软件著作权申请材料准备说明

## 1. 软著申请推荐正式名称

本次软件著作权申请推荐正式名称固定为：

```text
医疗数据数元计量与收益分配模拟系统 V1.0
```

该名称是本次软著申请唯一推荐的软件著作权登记名称，不与其他候选名称并列。

命名理由：

- 覆盖当前代码库的完整功能闭环：数元计量、质量评估、DAUS 贡献归因、收益分配模拟、报告生成和演示展示。
- 避免使用历史兼容名称 `token_weighting`。
- 避免仅以 DAUS 命名单独算法，导致忽略当前仓库中的 Shuyuan metering、allocation、reporting 和 demo UI 系统能力。

名称边界：

- 本次软著申请仅使用“医疗数据数元计量与收益分配模拟系统 V1.0”作为正式登记名称。
- DAUS 保留为 Data Asset Utility Shapley 算法模块名称，不作为软件著作权登记名称。
- `dataValueAllocation` 保留为代码仓库名称，不作为软件著作权登记名称。
- `token_weighting` 仅作为历史兼容名称说明，不作为软件著作权登记名称。
- 不在申请材料中并列展示其他候选软件名称；如需单独申请算法模块，应另行准备独立材料。

## 2. 软件概述

本软件面向医疗数据合作场景，提供医疗字段价值计量、数据质量调整、数据资产效用归因、收益分配模拟和本地报告展示能力。

系统不处理真实患者数据，不提供正式合同分成裁决，不包含区块链、数字货币、证券化、生产数据库、认证系统或云部署能力。

## 3. 系统架构

建议在设计说明书中按以下模块描述：

```text
Quality Assessment
  -> Shuyuan Metering
  -> DAUS Contribution Attribution
  -> Allocation Simulation
  -> Reporting
  -> Demo UI / Demo API
```

主要代码目录：

- `src/shuyuan_metering/`：数元计量、字段价值映射、场景系数和质量调整因子。
- `src/quality_assessment/`：七个一级维度、十七个二级指标、质量评分和质量因子建议。
- `src/daus/`：Data Asset Utility Shapley 贡献归因核心。
- `src/daus_adapters/`：数元与 DAUS、DAUS 与分配输入之间的适配。
- `src/allocation/`：多方案收益分配模拟、合同约束和条件 Shapley 模拟。
- `src/reporting/`：本地报告 artifact 生成。
- `src/demo_api/`：本地演示 API。
- `demo_ui/src/`：演示前端。

## 4. 功能模块

### 4.1 数元计量

核心公式：

```text
measured_shuyuan_cost =
  base_shuyuan * scenario_coefficient * quality_adjustment_factor
```

该模块输出可审计的字段级数元计量结果，并可聚合为主体级贡献信号。

### 4.2 质量评估

质量评估采用七个一级维度和十七个二级指标，按权重形成总质量分。质量因子用于数元计量调整，不作为合规风险乘数。

### 4.3 DAUS 贡献归因

DAUS 是 Data Asset Utility Shapley，不是普通加权评分模块。

传统 Data Shapley：

```text
v(S) = model_performance(S)
```

DAUS：

```text
v_DAUS(S) = utility_score(S)
```

DAUS 通过可审计的数据资产效用函数构造联盟效用，并使用边际贡献进行主体贡献归因。

### 4.4 收益分配模拟

支持加权贡献方案、合同比例方案、条件 Shapley 模拟和合同约束。Shapley 在字段级边际贡献输入不足时返回 `not_applicable`，不得伪造结果。

### 4.5 报告生成

报告模块只消费公开结果对象，不重新计算数元、质量评分、DAUS 或分配算法。报告用于模拟分析和审计支持，不构成法律认证。

### 4.6 演示界面

Demo UI 展示数元计量、DAUS 贡献归因、分配模拟和演示报告下载。前端数据为静态或本地演示 API 返回的模拟数据。

## 5. 数据结构材料

建议在说明书中列出以下代表性数据结构：

- `StandardMedicalField`
- `BaseShuyuanMapping`
- `ScenarioCoefficient`
- `QualityAdjustmentFactor`
- `ShuyuanMeasurementInput`
- `ShuyuanMeasurementResult`
- `QualityAssessmentInput`
- `QualityAssessmentResult`
- `ContributionSubject`
- `ContributionSignal`
- `UtilityComputationInput`
- `UtilityComputationResult`
- `ParticipantContributionInput`
- `AllocationSimulationRequest`
- `AllocationSchemeResult`
- `ShuyuanReportingBundle`

## 6. 输入输出

输入：

- 医疗标准字段信息；
- 基础数元映射；
- 场景系数；
- 质量评分；
- 主体贡献证据；
- 分配方案配置；
- 合同约束配置；
- 演示场景参数。

输出：

- 字段级数元计量结果；
- 主体级贡献信号；
- DAUS 贡献归因结果；
- 多方案收益分配模拟结果；
- Markdown、CSV、JSON、JSONL 报告 artifact；
- Demo UI 展示结果和下载材料。

## 7. 运行环境

建议说明书采用以下运行环境描述：

- Python 3.12 或兼容版本；
- Node.js + npm；
- React + Vite 本地演示前端；
- 标准库为 Python 后端主要依赖；
- 前端依赖通过 `demo_ui/package.json` 声明。

验证命令：

```text
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider
npm --prefix demo_ui run test
npm --prefix demo_ui run build
```

## 8. 源代码材料范围

建议纳入软著源代码材料的原创核心文件：

- `src/shuyuan_metering/*.py`
- `src/quality_assessment/*.py`
- `src/daus/*.py`
- `src/daus_adapters/*.py`
- `src/allocation/*.py`
- `src/reporting/*.py`
- `src/demo_api/*.py`
- `demo_ui/src/**/*.ts`
- `demo_ui/src/**/*.tsx`
- `demo_ui/src/**/*.css`

不建议纳入软著源代码材料：

- `demo_ui/node_modules/`
- `demo_ui/dist/`
- `demo_ui/package-lock.json`
- `demo_ui/tsconfig.tsbuildinfo`
- `__pycache__/`
- `.pytest_cache/`
- `*.pyc`
- `docs/source_materials/`
- `tests/`
- `src/token_weighting/`，除非作为历史兼容说明附录。

## 9. 第三方依赖声明

第三方依赖不属于本软件原创源代码，应在申请材料中声明为运行环境或开源依赖。

当前依赖初筛未发现 GPL、AGPL、LGPL 或 SSPL 强 copyleft 依赖。前端依赖主要为 MIT、Apache-2.0、BSD、ISC 等常见宽松协议。

## 10. 前 30 页 + 后 30 页代码材料建议

建议优先按以下模块组合导出代码：

前 30 页：

1. `src/shuyuan_metering/schemas.py`
2. `src/shuyuan_metering/rules.py`
3. `src/shuyuan_metering/aggregator.py`
4. `src/quality_assessment/schemas.py`
5. `src/quality_assessment/scoring.py`
6. `src/daus/schemas.py`
7. `src/daus/calculator.py`

后 30 页：

1. `src/allocation/contribution_inputs.py`
2. `src/allocation/simulation.py`
3. `src/allocation/allocation_pipeline.py`
4. `src/reporting/shuyuan_artifacts.py`
5. `src/demo_api/allocation_simulation.py`
6. `demo_ui/src/App.tsx`
7. `demo_ui/src/components/SimulationComparison.tsx`
8. `demo_ui/src/components/ReportDownloadPanel.tsx`

如材料页数仍超过要求，可按模块裁剪，但应保留数据结构、核心算法、输入输出和报告生成逻辑。

## 11. 申请前检查清单

- 统一软件著作权申请推荐正式名称为“医疗数据数元计量与收益分配模拟系统 V1.0”。
- DAUS、`dataValueAllocation` 和历史候选名称只作为算法模块名、代码仓库名或历史说明，不作为软件著作权登记名称。
- 排除第三方依赖、构建产物、缓存、测试产物和 source materials。
- 保留源代码页眉、页码和文件路径。
- 在说明书中注明演示数据不包含真实患者信息。
- 在说明书中注明系统输出为模拟测算和谈判支持，不是最终合同裁决。
- 在说明书中注明第三方依赖不属于原创登记代码。
