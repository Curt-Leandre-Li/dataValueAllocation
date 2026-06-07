export type DemoStatus = "模拟样例" | "未执行";

export type ExpertBaseShuyuanMapping = {
  fieldCode: string;
  fieldName: string;
  baseShuyuan: number;
  rationale: string;
  configuredBy: string;
  evidenceLabel: string;
  sourceLabel: string;
  isDemoData: true;
};

export type ScenarioCoefficientConfig = {
  scenarioName: string;
  factorGroup: string;
  coefficient: number;
  rationale: string;
  sourceLabel: string;
};

export type QualityFactorBand = {
  scoreRange: string;
  factor: string;
  prdBasis: string;
  approvalStatus: string;
};

export type ExpertConfigurationDemo = {
  title: string;
  summary: string;
  demoStatus: DemoStatus;
  baseMappings: ExpertBaseShuyuanMapping[];
  scenarioCoefficients: ScenarioCoefficientConfig[];
  qualityFactorPolicy: QualityFactorBand[];
  notes: string[];
};

export type RegistrationBoundaryItem = {
  title: string;
  prdRequirement: string;
  demoStatus: DemoStatus;
  localDemoHandling: string;
};

export type RegistrationBoundaryDemo = {
  title: string;
  summary: string;
  items: RegistrationBoundaryItem[];
  notes: string[];
};
