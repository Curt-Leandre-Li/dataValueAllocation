import type {
  HospitalAllocation,
  ScenarioCalculation,
  ScenarioDefinition,
  ShuyuanDefinition,
} from "../types";
import type { DemoAllocationScheme } from "../domain/allocation";

export const LOCAL_ALLOCATION_SIMULATION_ENDPOINT = "/api/allocation/simulate";

type AllocationSimulationRequestInput = {
  scenario: ScenarioDefinition;
  recordCount: number;
  selectedShuyuanItems: ShuyuanDefinition[];
  shuyuanUnitPrice: number;
};

export type AllocationSimulationRequest = {
  scenario_id: string;
  record_count: number;
  selected_shuyuan_items: {
    id: string;
    label: string;
    shuyuan_cost: number;
  }[];
  shuyuan_unit_price: number;
  participants: {
    participant_id: string;
    participant_display_name: string;
    shuyuan_contribution: number;
    contract_ratio?: number;
  }[];
  algorithm_strategy?: "legacy" | "md_dshap";
};

export type AllocationSimulationResponse = {
  status: "applicable" | "not_applicable";
  metrics: {
    participant_count: number;
    selected_shuyuan_cost: string;
    total_shuyuan: string;
    estimated_revenue_pool: string;
  };
  revenue_pools: {
    source_pool: string;
    processor_pool: string;
    application_pool: string;
  };
  schemes: {
    scheme_id: string;
    scheme_name: string;
    allocator_type: string;
    status: "applicable" | "not_applicable";
    total_allocated?: string;
    assumptions: string[];
    not_applicable_reason?: string;
    allocations: {
      participant_id: string;
      participant_display_name: string;
      raw_contribution: string;
      normalized_share: string;
      allocated_amount: string;
      contribution_source_type?: string;
      contribution_source_label?: string;
      source_assumption?: string;
    }[];
  }[];
  diagnostics: Record<string, unknown>;
  data_disclosure: string;
};

export type BackendSimulationView = {
  calculation: ScenarioCalculation;
  schemes: DemoAllocationScheme[];
  dataDisclosure: string;
};

export const emptyBackendCalculation: ScenarioCalculation = {
  selectedShuyuanCost: 0,
  totalShuyuan: 0,
  estimatedPrice: 0,
  pools: {
    sourcePool: 0,
    processorPool: 0,
    applicationPool: 0,
  },
  hospitalAllocations: [],
};

export function buildAllocationSimulationRequest({
  scenario,
  recordCount,
  selectedShuyuanItems,
  shuyuanUnitPrice,
}: AllocationSimulationRequestInput): AllocationSimulationRequest {
  return {
    scenario_id: scenario.id,
    record_count: recordCount,
    selected_shuyuan_items: selectedShuyuanItems.map((item) => ({
      id: item.id,
      label: item.label,
      shuyuan_cost: item.shuyuanCost,
    })),
    shuyuan_unit_price: shuyuanUnitPrice,
    participants: scenario.hospitals.map((participant) => ({
      participant_id: participant.id,
      participant_display_name: participant.name,
      shuyuan_contribution: participant.shuyuanContribution,
      ...(participant.contractRatio === undefined
        ? {}
        : { contract_ratio: participant.contractRatio }),
    })),
  };
}

export async function fetchAllocationSimulation(
  request: AllocationSimulationRequest,
  signal?: AbortSignal
): Promise<AllocationSimulationResponse> {
  const response = await fetch(LOCAL_ALLOCATION_SIMULATION_ENDPOINT, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(request),
    signal,
  });
  if (!response.ok) {
    throw new Error(`Local demo API returned ${response.status}`);
  }
  return response.json() as Promise<AllocationSimulationResponse>;
}

export function mapAllocationSimulationResponse(
  response: AllocationSimulationResponse
): BackendSimulationView {
  const weightedScheme = response.schemes.find(
    (scheme) => scheme.scheme_id === "weighted_contribution"
  );
  const weightedAllocations = weightedScheme?.allocations ?? [];

  return {
    calculation: {
      selectedShuyuanCost: toNumber(response.metrics.selected_shuyuan_cost),
      totalShuyuan: toNumber(response.metrics.total_shuyuan),
      estimatedPrice: toNumber(response.metrics.estimated_revenue_pool),
      pools: {
        sourcePool: toNumber(response.revenue_pools.source_pool),
        processorPool: toNumber(response.revenue_pools.processor_pool),
        applicationPool: toNumber(response.revenue_pools.application_pool),
      },
      hospitalAllocations: weightedAllocations.map(toHospitalAllocation),
    },
    schemes: response.schemes.map(toDemoScheme),
    dataDisclosure: response.data_disclosure,
  };
}

function toHospitalAllocation(
  allocation: AllocationSimulationResponse["schemes"][number]["allocations"][number]
): HospitalAllocation {
  return {
    id: allocation.participant_id,
    name: allocation.participant_display_name,
    shuyuanContribution: toNumber(allocation.raw_contribution),
    contributionShare: toNumber(allocation.normalized_share),
    allocatedAmount: toNumber(allocation.allocated_amount),
  };
}

function toDemoScheme(
  scheme: AllocationSimulationResponse["schemes"][number]
): DemoAllocationScheme {
  return {
    schemeId: scheme.scheme_id,
    schemeName: scheme.scheme_name,
    allocatorType: scheme.allocator_type,
    status: scheme.status,
    assumptions: scheme.assumptions,
    notApplicableReason: scheme.not_applicable_reason,
    allocations: scheme.allocations.map((allocation) => ({
      participantId: allocation.participant_id,
      participantName: allocation.participant_display_name,
      contributionValue:
        allocation.raw_contribution === "" ? undefined : toNumber(allocation.raw_contribution),
      adjustedShuyuan:
        allocation.raw_contribution === "" ? undefined : toNumber(allocation.raw_contribution),
      dausScore:
        allocation.raw_contribution === "" ? undefined : toNumber(allocation.raw_contribution),
      allocatedAmount: toNumber(allocation.allocated_amount),
      sharePercent: toNumber(allocation.normalized_share) * 100,
    })),
  };
}

function toNumber(value: string | number | undefined): number {
  if (value === undefined || value === "") {
    return 0;
  }
  return Number(value);
}
