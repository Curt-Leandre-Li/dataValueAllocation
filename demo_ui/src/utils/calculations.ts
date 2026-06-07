import type {
  HospitalAllocation,
  HospitalContribution,
  RevenuePools,
  ScenarioCalculation,
  ShuyuanDefinition,
} from "../types";

export function sumShuyuanCosts(shuyuanItems: ShuyuanDefinition[]): number {
  return shuyuanItems.reduce(
    (total, shuyuanItem) => total + shuyuanItem.shuyuanCost,
    0
  );
}

export function calculateTotalShuyuan(
  recordCount: number,
  selectedShuyuanItems: ShuyuanDefinition[]
): number {
  return recordCount * sumShuyuanCosts(selectedShuyuanItems);
}

export function calculateEstimatedPrice(
  totalShuyuan: number,
  shuyuanUnitPrice: number
): number {
  return totalShuyuan * shuyuanUnitPrice;
}

export function calculateRevenuePools(estimatedPrice: number): RevenuePools {
  return {
    sourcePool: estimatedPrice * 0.3,
    processorPool: estimatedPrice * 0.4,
    applicationPool: estimatedPrice * 0.3,
  };
}

export function calculateHospitalAllocations(
  hospitals: HospitalContribution[],
  sourcePool: number
): HospitalAllocation[] {
  const totalContribution = hospitals.reduce(
    (total, hospital) => total + hospital.shuyuanContribution,
    0
  );

  if (totalContribution <= 0) {
    return hospitals.map((hospital) => ({
      ...hospital,
      contributionShare: 0,
      allocatedAmount: 0,
    }));
  }

  return hospitals.map((hospital) => {
    const contributionShare = hospital.shuyuanContribution / totalContribution;
    return {
      ...hospital,
      contributionShare,
      allocatedAmount: sourcePool * contributionShare,
    };
  });
}

export function calculateScenario(
  recordCount: number,
  selectedShuyuanItems: ShuyuanDefinition[],
  shuyuanUnitPrice: number,
  hospitals: HospitalContribution[]
): ScenarioCalculation {
  const selectedShuyuanCost = sumShuyuanCosts(selectedShuyuanItems);
  const totalShuyuan = recordCount * selectedShuyuanCost;
  const estimatedPrice = calculateEstimatedPrice(totalShuyuan, shuyuanUnitPrice);
  const pools = calculateRevenuePools(estimatedPrice);
  const hospitalAllocations = calculateHospitalAllocations(
    hospitals,
    pools.sourcePool
  );

  return {
    selectedShuyuanCost,
    totalShuyuan,
    estimatedPrice,
    pools,
    hospitalAllocations,
  };
}
