import type { DemoAllocationScheme } from "../domain/allocation";
import type { ScenarioHeatmapItem, ShuyuanFactor } from "../domain/shuyuan";

export function getFactorForScenario(
  factors: ShuyuanFactor[],
  scenarioId: string
): ShuyuanFactor {
  return (
    factors.find((factor) => factor.scenarioId === scenarioId) ?? factors[0]
  );
}

export function filterFactorsByScenario(
  factors: ShuyuanFactor[],
  scenarioId: string
): ShuyuanFactor[] {
  return factors.filter((factor) => factor.scenarioId === scenarioId);
}

export function sortHeatmapByInvocationCount(
  items: ScenarioHeatmapItem[]
): ScenarioHeatmapItem[] {
  return [...items].sort((left, right) => right.invocationCount - left.invocationCount);
}

export function getMaxInvocationCount(items: ScenarioHeatmapItem[]): number {
  return Math.max(1, ...items.map((item) => item.invocationCount));
}

export function getSchemeTotalAllocated(scheme: DemoAllocationScheme): number {
  return scheme.allocations.reduce(
    (total, allocation) => total + allocation.allocatedAmount,
    0
  );
}
