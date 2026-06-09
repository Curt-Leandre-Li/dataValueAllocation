import type { DemoAllocationScheme } from "../domain/allocation";

export const allocationSimulationSchemes: DemoAllocationScheme[] = [
  {
    schemeId: "weighted_contribution",
    schemeName: "加权贡献分方案",
    allocatorType: "WeightedContributionAllocator",
    status: "applicable",
    assumptions: ["以公开贡献值作为分配依据", "不使用隐藏字段作为评分来源"],
    allocations: [
      {
        participantId: "source_alpha",
        participantName: "医院 A",
        contributionValue: 42,
        adjustedShuyuan: 42,
        dausScore: 42,
        allocatedAmount: 420000,
        sharePercent: 42,
      },
      {
        participantId: "source_beta",
        participantName: "医院 B",
        contributionValue: 33,
        adjustedShuyuan: 33,
        dausScore: 33,
        allocatedAmount: 330000,
        sharePercent: 33,
      },
      {
        participantId: "source_gamma",
        participantName: "医院 C",
        contributionValue: 25,
        adjustedShuyuan: 25,
        dausScore: 25,
        allocatedAmount: 250000,
        sharePercent: 25,
      },
    ],
  },
  {
    schemeId: "contract_ratio",
    schemeName: "合同比例方案",
    allocatorType: "ContractRatioAllocator",
    status: "applicable",
    assumptions: ["比例来自演示合同参数", "比例可配置且总和为 1"],
    allocations: [
      {
        participantId: "source_alpha",
        participantName: "医院 A",
        allocatedAmount: 360000,
        sharePercent: 36,
      },
      {
        participantId: "source_beta",
        participantName: "医院 B",
        allocatedAmount: 340000,
        sharePercent: 34,
      },
      {
        participantId: "source_gamma",
        participantName: "医院 C",
        allocatedAmount: 300000,
        sharePercent: 30,
      },
    ],
  },
  {
    schemeId: "shapley_simulation",
    schemeName: "DAUS / Shapley 模拟方案",
    allocatorType: "ShapleySimulationAllocator",
    status: "not_applicable",
    assumptions: [
      "DAUS 使用字段级边际贡献输入时可进入 Shapley 测算",
      "当前静态演示不伪造实测模型贡献",
    ],
    notApplicableReason:
      "缺少字段级边际贡献输入。当前正式分配结果暂不计算 DAUS Shapley，当前演示不伪造结果。",
    allocations: [],
  },
];
