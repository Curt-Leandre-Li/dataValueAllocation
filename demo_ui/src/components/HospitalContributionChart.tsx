import type { HospitalAllocation } from "../types";
import { formatCurrency, formatPercent } from "../utils/formatters";

type HospitalContributionChartProps = {
  allocations: HospitalAllocation[];
  labels: {
    shuyuanContribution: string;
    allocatedAmount: string;
    allocationShare: string;
  };
};

export function HospitalContributionChart({
  allocations,
  labels,
}: HospitalContributionChartProps) {
  const maxAmount = Math.max(
    1,
    ...allocations.map((allocation) => allocation.allocatedAmount)
  );

  return (
    <div className="hospital-chart">
      {allocations.map((allocation) => (
        <div className="hospital-row" key={allocation.id}>
          <div>
            <strong>{allocation.name}</strong>
            <span>
              {labels.shuyuanContribution}:{" "}
              {allocation.shuyuanContribution.toLocaleString("zh-CN")}
            </span>
          </div>
          <div className="bar-track">
            <div
              className="bar-fill"
              style={{
                width: `${(allocation.allocatedAmount / maxAmount) * 100}%`,
              }}
            />
          </div>
          <strong>
            {labels.allocatedAmount}: {formatCurrency(allocation.allocatedAmount)}
          </strong>
          <small>
            {labels.allocationShare}: {formatPercent(allocation.contributionShare)}
          </small>
        </div>
      ))}
    </div>
  );
}
