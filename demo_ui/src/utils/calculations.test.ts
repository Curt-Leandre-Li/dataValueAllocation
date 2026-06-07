import { describe, expect, it } from "vitest";
import { scenarios } from "../config/scenarios";
import {
  calculateEstimatedPrice,
  calculateHospitalAllocations,
  calculateRevenuePools,
  calculateScenario,
  calculateTotalShuyuan,
  sumShuyuanCosts,
} from "./calculations";

describe("medical data metering calculations", () => {
  it("keeps exactly three temporary medical scenarios with expected default totals", () => {
    expect(scenarios.map((scenario) => scenario.name)).toEqual([
      "肿瘤精准诊疗",
      "糖尿病慢病管理",
      "传染病监测预警",
    ]);
    expect(
      scenarios.map((scenario) => sumShuyuanCosts(scenario.shuyuanItems))
    ).toEqual([76, 45, 70]);
  });

  it("calculates total Shuyuan from record count and selected Shuyuan costs", () => {
    const oncology = scenarios[0];

    expect(calculateTotalShuyuan(10, oncology.shuyuanItems)).toBe(760);
  });

  it("calculates estimated price and revenue pools from Shuyuan price", () => {
    const estimatedPrice = calculateEstimatedPrice(760, 0.8);
    const pools = calculateRevenuePools(estimatedPrice);

    expect(estimatedPrice).toBe(608);
    expect(pools).toEqual({
      sourcePool: 182.4,
      processorPool: 243.20000000000002,
      applicationPool: 182.4,
    });
  });

  it("allocates hospital source pool from Shuyuan contribution shares", () => {
    const allocations = calculateHospitalAllocations(
      [
        { id: "mock_hospital_a", name: "医院 A", shuyuanContribution: 60 },
        { id: "mock_hospital_b", name: "医院 B", shuyuanContribution: 30 },
        { id: "mock_hospital_c", name: "医院 C", shuyuanContribution: 10 },
      ],
      300
    );

    expect(allocations.map((allocation) => allocation.allocatedAmount)).toEqual([
      180,
      90,
      30,
    ]);
    expect(
      allocations.reduce((total, allocation) => total + allocation.allocatedAmount, 0)
    ).toBe(300);
  });

  it("calculates a full scenario without quality fields", () => {
    const scenario = scenarios[1];
    const result = calculateScenario(
      scenario.defaultRecordCount,
      scenario.shuyuanItems,
      scenario.defaultShuyuanUnitPrice,
      scenario.hospitals
    );
    const calculationSource = [
      sumShuyuanCosts,
      calculateTotalShuyuan,
      calculateEstimatedPrice,
      calculateRevenuePools,
      calculateHospitalAllocations,
      calculateScenario,
    ]
      .map((fn) => fn.toString())
      .join("\n");

    expect(result.totalShuyuan).toBe(81000);
    expect(result.estimatedPrice).toBe(44550);
    expect(calculationSource).not.toContain("quality_score");
    expect(calculationSource).not.toContain("quality_weight");
  });
});
