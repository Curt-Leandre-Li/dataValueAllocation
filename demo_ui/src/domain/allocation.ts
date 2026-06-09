export type AllocationSchemeStatus = "applicable" | "not_applicable";

export type DemoAllocationParticipant = {
  participantId: string;
  participantName: string;
  contributionValue?: number;
  adjustedShuyuan?: number;
  dausScore?: number;
  allocatedAmount: number;
  sharePercent?: number;
};

export type DemoAllocationScheme = {
  schemeId: string;
  schemeName: string;
  allocatorType: string;
  status: AllocationSchemeStatus;
  assumptions: string[];
  notApplicableReason?: string;
  allocations: DemoAllocationParticipant[];
};

export type ShapleyDemoParticipant = {
  name: string;
  dataItems: string[];
};

export type ProjectUtilityExample = {
  name: string;
  utilityValue: number;
};

export type ShapleyContributionExample = {
  name: string;
  contributionValue: number;
  sharePercent: string;
};

export type SourcePoolAllocationExample = {
  name: string;
  sharePercent: string;
  allocatedAmount: string;
};

export type ShapleyBusinessDemo = {
  title: string;
  subtitle: string;
  conclusion: string;
  participants: ShapleyDemoParticipant[];
  utilityExamples: ProjectUtilityExample[];
  contributionExamples: ShapleyContributionExample[];
  sourcePoolAssumption: string;
  sourcePoolAllocations: SourcePoolAllocationExample[];
  distinctionNote: string;
  simulationNotice: string;
};
