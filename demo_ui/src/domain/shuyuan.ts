export type DemoEvidenceLevel = "demo_expert_assumption";
export type DemoSourceType = "demo_fixture";

export type ShuyuanFactor = {
  id: string;
  name: string;
  scenarioId: string;
  scenarioName: string;
  factorGroup: string;
  fieldName: string;
  baseShuyuan: number;
  scenarioCoefficient: number;
  qualityAdjustmentFactor: number;
  finalShuyuanCost: number;
  factorAttribute: string;
  relatedFactors: string[];
  applications: string[];
  weightRationale: string;
  assumptions: string[];
  demoSource: string;
  evidenceLevel: DemoEvidenceLevel;
  sourceType: DemoSourceType;
  isDemoData: true;
};

export type ScenarioHeatmapItem = {
  scenarioId: string;
  scenarioName: string;
  invocationCount: number;
  shuyuanConsumptionMultiplier: number;
  demandIntensity: "高需求" | "稳定需求" | "长尾需求";
};
