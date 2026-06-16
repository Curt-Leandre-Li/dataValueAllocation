import { describe, expect, it } from "vitest";
import type { ScenarioDefinition } from "../types";
import {
  buildAllocationSimulationRequest,
  emptyBackendCalculation,
  mapAllocationSimulationResponse,
} from "./allocationSimulation";

const scenario: ScenarioDefinition = {
  id: "demo",
  name: "Demo",
  subtitle: "Demo scenario",
  defaultRecordShuyuanTotal: 35,
  defaultRecordCount: 10,
  defaultShuyuanUnitPrice: 2,
  shuyuanItems: [
    { id: "gene", label: "Gene", description: "Gene field", shuyuanCost: 25 },
    { id: "pathology", label: "Pathology", description: "Pathology field", shuyuanCost: 10 },
  ],
  hospitals: [
    {
      id: "source-a",
      name: "Source A",
      shuyuanContribution: 60,
      contractRatio: 0.5,
    },
    {
      id: "source-b",
      name: "Source B",
      shuyuanContribution: 40,
      contractRatio: 0.5,
    },
  ],
  qualityReadiness: [],
};

describe("allocation simulation API adapter", () => {
  it("builds the local demo API request from UI state", () => {
    const request = buildAllocationSimulationRequest({
      scenario,
      recordCount: 10,
      selectedShuyuanItems: scenario.shuyuanItems,
      shuyuanUnitPrice: 2,
    });

    expect(request).toEqual({
      scenario_id: "demo",
      record_count: 10,
      selected_shuyuan_items: [
        { id: "gene", label: "Gene", shuyuan_cost: 25 },
        { id: "pathology", label: "Pathology", shuyuan_cost: 10 },
      ],
      shuyuan_unit_price: 2,
      participants: [
        {
          participant_id: "source-a",
          participant_display_name: "Source A",
          shuyuan_contribution: 60,
          contract_ratio: 0.5,
        },
        {
          participant_id: "source-b",
          participant_display_name: "Source B",
          shuyuan_contribution: 40,
          contract_ratio: 0.5,
        },
      ],
    });
  });

  it("maps backend response into UI display contracts", () => {
    const mapped = mapAllocationSimulationResponse({
      status: "applicable",
      metrics: {
        participant_count: 2,
        selected_shuyuan_cost: "35",
        total_shuyuan: "350",
        estimated_revenue_pool: "700",
      },
      revenue_pools: {
        source_pool: "210",
        processor_pool: "280",
        application_pool: "210",
      },
      schemes: [
        {
          scheme_id: "weighted_contribution",
          scheme_name: "Weighted contribution",
          allocator_type: "weighted_contribution",
          status: "applicable",
          assumptions: ["backend result"],
          allocations: [
            {
              participant_id: "source-a",
              participant_display_name: "Source A",
              raw_contribution: "60",
              normalized_share: "0.6",
              allocated_amount: "126",
            },
          ],
        },
        {
          scheme_id: "shapley_simulation",
          scheme_name: "Shapley",
          allocator_type: "shapley",
          status: "not_applicable",
          assumptions: ["requires field-level input"],
          not_applicable_reason: "field-level marginal contribution inputs are required",
          allocations: [],
        },
      ],
      diagnostics: {},
      data_disclosure: "local_demo_api_only_no_real_patient_data",
    });

    expect(mapped.calculation).toEqual({
      selectedShuyuanCost: 35,
      totalShuyuan: 350,
      estimatedPrice: 700,
      pools: {
        sourcePool: 210,
        processorPool: 280,
        applicationPool: 210,
      },
      hospitalAllocations: [
        {
          id: "source-a",
          name: "Source A",
          shuyuanContribution: 60,
          contributionShare: 0.6,
          allocatedAmount: 126,
        },
      ],
    });
    expect(mapped.schemes[0].schemeId).toBe("weighted_contribution");
    expect(mapped.schemes[0].allocations[0].sharePercent).toBe(60);
    expect(mapped.schemes[1].status).toBe("not_applicable");
  });

  it("keeps unavailable backend state empty instead of using static fallback results", () => {
    expect(emptyBackendCalculation).toEqual({
      selectedShuyuanCost: 0,
      totalShuyuan: 0,
      estimatedPrice: 0,
      pools: {
        sourcePool: 0,
        processorPool: 0,
        applicationPool: 0,
      },
      hospitalAllocations: [],
    });
  });

  it("maps applicable backend MD-DShap scheme results for display", () => {
    const mapped = mapAllocationSimulationResponse({
      status: "applicable",
      metrics: {
        participant_count: 2,
        selected_shuyuan_cost: "35",
        total_shuyuan: "350",
        estimated_revenue_pool: "700",
      },
      revenue_pools: {
        source_pool: "210",
        processor_pool: "280",
        application_pool: "210",
      },
      schemes: [
        {
          scheme_id: "shapley_simulation",
          scheme_name: "MD-DShap contribution matrix",
          allocator_type: "shapley",
          status: "applicable",
          total_allocated: "210",
          assumptions: ["MD-DShap used explicit task-level utility evidence."],
          allocations: [
            {
              participant_id: "source-a",
              participant_display_name: "Source A",
              raw_contribution: "40",
              normalized_share: "0.4",
              allocated_amount: "84",
            },
            {
              participant_id: "source-b",
              participant_display_name: "Source B",
              raw_contribution: "60",
              normalized_share: "0.6",
              allocated_amount: "126",
            },
          ],
        },
      ],
      diagnostics: {
        algorithm_strategy: "md_dshap",
      },
      data_disclosure: "local_demo_api_only_no_real_patient_data",
    });

    expect(mapped.schemes[0].status).toBe("applicable");
    expect(mapped.schemes[0].assumptions[0]).toContain("MD-DShap");
    expect(mapped.schemes[0].allocations[0]).toEqual({
      participantId: "source-a",
      participantName: "Source A",
      contributionValue: 40,
      adjustedShuyuan: 40,
      dausScore: 40,
      allocatedAmount: 84,
      sharePercent: 40,
    });
  });
});
