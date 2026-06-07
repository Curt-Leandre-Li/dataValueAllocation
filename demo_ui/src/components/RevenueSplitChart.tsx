import type { RevenuePools } from "../types";
import { formatCurrency } from "../utils/formatters";

type RevenueSplitChartProps = {
  pools: RevenuePools;
  labels: {
    chartLabel: string;
    source: string;
    processor: string;
    application: string;
    sourceShort: string;
    processorShort: string;
    applicationShort: string;
  };
};

export function RevenueSplitChart({ pools, labels }: RevenueSplitChartProps) {
  const poolRows = [
    {
      key: "sourcePool",
      label: labels.source,
      percent: "30%",
      shortLabel: labels.sourceShort,
    },
    {
      key: "processorPool",
      label: labels.processor,
      percent: "40%",
      shortLabel: labels.processorShort,
    },
    {
      key: "applicationPool",
      label: labels.application,
      percent: "30%",
      shortLabel: labels.applicationShort,
    },
  ] as const;

  return (
    <div className="split-card">
      <div className="donut" aria-label={labels.chartLabel}>
        <span>
          <strong>30 / 40 / 30</strong>
          <small>收益池结构</small>
        </span>
      </div>
      <div className="split-list">
        {poolRows.map((row) => (
          <div className="split-row" key={row.key}>
            <div>
              <span className="split-label">{row.label}</span>
              <small>{row.shortLabel}</small>
            </div>
            <strong className="split-percent">{row.percent}</strong>
            <strong className="split-amount">{formatCurrency(pools[row.key])}</strong>
          </div>
        ))}
      </div>
    </div>
  );
}
