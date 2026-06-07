import type { ExpertConfigurationDemo } from "../domain/prd";

export const expertConfigurationDemo: ExpertConfigurationDemo = {
  title: "专家配置台",
  summary:
    "展示 PRD 中由专家维护的基础数元映射、场景系数矩阵和质量因子分档。当前为专家估算 / 模拟样例，不连接真实系统。",
  demoStatus: "模拟样例",
  baseMappings: [
    {
      fieldCode: "DIAGNOSIS_CODE",
      fieldName: "诊断编码",
      baseShuyuan: 4,
      rationale: "诊断编码是场景识别和病例归组的基础字段，演示中设置为中等基础数元。",
      configuredBy: "数据实验室专家",
      evidenceLabel: "专家假设",
      sourceLabel: "模拟样例",
      isDemoData: true,
    },
    {
      fieldCode: "PATHOLOGY_GRADE",
      fieldName: "病理分级",
      baseShuyuan: 8,
      rationale: "病理分级直接影响诊疗路径和模型解释，演示中高于普通人口学字段。",
      configuredBy: "数据实验室专家",
      evidenceLabel: "专家假设",
      sourceLabel: "模拟样例",
      isDemoData: true,
    },
    {
      fieldCode: "GENE_MUTATION",
      fieldName: "基因突变结果",
      baseShuyuan: 20,
      rationale: "基因突变字段对精准诊疗分层和入组筛选有高贡献，演示中配置为高基础数元。",
      configuredBy: "数据实验室专家",
      evidenceLabel: "专家假设",
      sourceLabel: "模拟样例",
      isDemoData: true,
    },
  ],
  scenarioCoefficients: [
    {
      scenarioName: "肿瘤精准诊疗",
      factorGroup: "分子分型因子组",
      coefficient: 1.25,
      rationale: "该场景更依赖基因、病理和分期字段，因此场景系数较高。",
      sourceLabel: "专家估算",
    },
    {
      scenarioName: "糖尿病慢病管理",
      factorGroup: "慢病监测因子组",
      coefficient: 1,
      rationale: "该场景强调连续监测和随访，演示中保持基准场景系数。",
      sourceLabel: "专家估算",
    },
    {
      scenarioName: "传染病监测预警",
      factorGroup: "传播识别因子组",
      coefficient: 1.25,
      rationale: "该场景重视时效性、传播链和测序字段，演示中配置较高场景系数。",
      sourceLabel: "专家估算",
    },
  ],
  qualityFactorPolicy: [
    {
      scoreRange: "质量得分 ≥ 90",
      factor: "1.1",
      prdBasis: "PRD 示例分档",
      approvalStatus: "已按 PRD 示例展示",
    },
    {
      scoreRange: "70 ≤ 质量得分 < 90",
      factor: "1.0",
      prdBasis: "PRD 示例分档",
      approvalStatus: "已按 PRD 示例展示",
    },
    {
      scoreRange: "60 ≤ 质量得分 < 70",
      factor: "0.9",
      prdBasis: "implementation_assumption_pending_product_approval",
      approvalStatus: "实现假设，待产品确认",
    },
    {
      scoreRange: "质量得分 < 60",
      factor: "0.8",
      prdBasis: "PRD 示例分档",
      approvalStatus: "已按 PRD 示例展示",
    },
  ],
  notes: [
    "专家配置台仅展示 PRD 流程，不写入数据库。",
    "质量因子只影响数元计量展示，不作为合规风险乘数。",
    "当前配置均为演示数据，不包含真实患者信息。",
  ],
};
