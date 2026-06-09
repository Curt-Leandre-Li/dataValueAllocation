export type ShuyuanDefinition = {
  id: string;
  label: string;
  description: string;
  shuyuanCost: number;
};

export type HospitalContribution = {
  id: string;
  name: string;
  shuyuanContribution: number;
  contractRatio?: number;
};

export type QualityReadinessItem = {
  label: string;
  status: string;
  note: string;
};

export type ScenarioDefinition = {
  id: string;
  name: string;
  subtitle: string;
  defaultRecordShuyuanTotal: number;
  defaultRecordCount: number;
  defaultShuyuanUnitPrice: number;
  shuyuanItems: ShuyuanDefinition[];
  hospitals: HospitalContribution[];
  qualityReadiness: QualityReadinessItem[];
};

export type PoolName = "sourcePool" | "processorPool" | "applicationPool";

export type RevenuePools = Record<PoolName, number>;

export type HospitalAllocation = HospitalContribution & {
  contributionShare: number;
  allocatedAmount: number;
};

export type ScenarioCalculation = {
  selectedShuyuanCost: number;
  totalShuyuan: number;
  estimatedPrice: number;
  pools: RevenuePools;
  hospitalAllocations: HospitalAllocation[];
};
