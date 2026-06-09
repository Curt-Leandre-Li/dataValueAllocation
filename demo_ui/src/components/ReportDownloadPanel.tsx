import type {
  ScenarioCalculation,
  ScenarioDefinition,
  ShuyuanDefinition,
} from "../types";
import {
  formatCurrency,
  formatDecimalCurrency,
  formatNumber,
  formatPercent,
} from "../utils/formatters";

type ReportDownloadPanelProps = {
  calculation: ScenarioCalculation;
  recordCount: number;
  scenario: ScenarioDefinition;
  selectedShuyuanItems: ShuyuanDefinition[];
  shuyuanUnitPrice: number;
};

const demoNotice =
  "当前为本地联调演示，页面参数提交本地 demo API 计算；不连接外部系统，不包含真实患者信息，不代表最终合同分成。";

function downloadTextFile(filename: string, content: string, mimeType: string) {
  const blob = new Blob([content], { type: `${mimeType};charset=utf-8` });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}

function buildMarkdownReport({
  calculation,
  recordCount,
  scenario,
  selectedShuyuanItems,
  shuyuanUnitPrice,
}: ReportDownloadPanelProps) {
  const selectedRows = selectedShuyuanItems
    .map(
      (item) =>
        `| ${item.label} | ${item.description} | ${formatNumber(item.shuyuanCost)} |`
    )
    .join("\n");
  const allocationRows = calculation.hospitalAllocations
    .map(
      (allocation) =>
        `| ${allocation.name} | ${formatNumber(allocation.shuyuanContribution)} | ${formatNumber(allocation.shuyuanContribution)} | ${formatPercent(allocation.contributionShare)} | ${formatCurrency(allocation.allocatedAmount)} |`
    )
    .join("\n");

  return `# 模拟分析报告

${demoNotice}

## 演示场景

- 场景：${scenario.name}
- 病例数量：${formatNumber(recordCount)} 例
- 演示计价单价：${formatDecimalCurrency(shuyuanUnitPrice)} / 数元
- 已选择数元：${selectedShuyuanItems.length} 项

## 数元计量摘要

- 单病例数元：${formatNumber(calculation.selectedShuyuanCost)}
- 总数元消耗：${formatNumber(calculation.totalShuyuan)}
- 演示收益池：${formatCurrency(calculation.estimatedPrice)}
- 来源方收益池：${formatCurrency(calculation.pools.sourcePool)}
- 加工运营收益池：${formatCurrency(calculation.pools.processorPool)}
- 应用转化收益池：${formatCurrency(calculation.pools.applicationPool)}

## 已选择数元

| 数元名称 | 说明 | 单病例数元 |
| --- | --- | ---: |
${selectedRows}

## 来源方分配模拟

| 来源方 | 调整数元 | DAUS score | 贡献占比 | 分配金额 |
| --- | ---: | ---: | ---: | ---: |
${allocationRows}

## 演示边界

- 当前下载材料仅用于会议讲解。
- 不包含真实患者信息、真实医院数据或生产系统输出。
- DAUS Shapley 测算在字段级边际贡献输入不足时仍应显示为输入不足，不应补造结果。
- 最终分成需结合授权范围、合同约定、合规审查和商务谈判确认。
`;
}

function buildAllocationCsv(calculation: ScenarioCalculation) {
  const header = "来源方,调整数元,DAUS score,贡献占比,分配金额,演示说明";
  const rows = calculation.hospitalAllocations.map((allocation) =>
    [
      allocation.name,
      allocation.shuyuanContribution.toString(),
      allocation.shuyuanContribution.toString(),
      formatPercent(allocation.contributionShare),
      allocation.allocatedAmount.toFixed(2),
      "静态模拟数据，非最终合同分成",
    ]
      .map((value) => `"${value.replace(/"/g, '""')}"`)
      .join(",")
  );
  return ["\ufeff" + header, ...rows].join("\n");
}

function buildRunSummaryJson({
  calculation,
  recordCount,
  scenario,
  selectedShuyuanItems,
  shuyuanUnitPrice,
}: ReportDownloadPanelProps) {
  return JSON.stringify(
    {
      artifact_type: "demo_run_summary",
      generated_by: "local_demo_api_frontend",
      is_demo_data: true,
      disclaimer: demoNotice,
      scenario: {
        id: scenario.id,
        name: scenario.name,
      },
      inputs: {
        record_count: recordCount,
        shuyuan_unit_price: shuyuanUnitPrice,
        selected_shuyuan_count: selectedShuyuanItems.length,
        selected_shuyuan_names: selectedShuyuanItems.map((item) => item.label),
      },
      results: {
        per_record_shuyuan: calculation.selectedShuyuanCost,
        total_shuyuan: calculation.totalShuyuan,
        estimated_revenue_pool: calculation.estimatedPrice,
        revenue_pools: calculation.pools,
        source_allocations: calculation.hospitalAllocations.map((allocation) => ({
          source_name: allocation.name,
          shuyuan_contribution: allocation.shuyuanContribution,
          contribution_share: allocation.contributionShare,
          allocated_amount: allocation.allocatedAmount,
        })),
      },
      boundaries: [
        "local_demo_api_only",
        "no_external_api",
        "no_real_patient_data",
        "no_final_contract_split",
      ],
    },
    null,
    2
  );
}

export function ReportDownloadPanel(props: ReportDownloadPanelProps) {
  return (
    <section className="section" aria-labelledby="report-download-title">
      <div className="section-heading">
        <p className="eyebrow">演示材料</p>
        <h2 id="report-download-title">报告下载 / 演示材料</h2>
        <p>{demoNotice}</p>
      </div>
      <div className="simulation-grid">
        <article className="simulation-card">
          <div className="simulation-head">
            <div>
              <span>Markdown</span>
              <h3>模拟分析报告</h3>
            </div>
          </div>
          <p>包含当前场景、数元计量摘要、收益池结构和来源方分配模拟。</p>
          <button
            onClick={() =>
              downloadTextFile(
                "demo_simulated_analysis_report.md",
                buildMarkdownReport(props),
                "text/markdown"
              )
            }
            type="button"
          >
            下载模拟报告
          </button>
        </article>
        <article className="simulation-card">
          <div className="simulation-head">
            <div>
              <span>CSV</span>
              <h3>分配结果</h3>
            </div>
          </div>
          <p>导出医院来源方的模拟数元贡献、贡献占比和分配金额。</p>
          <button
            onClick={() =>
              downloadTextFile(
                "demo_simulated_allocation_results.csv",
                buildAllocationCsv(props.calculation),
                "text/csv"
              )
            }
            type="button"
          >
            下载分配结果
          </button>
        </article>
        <article className="simulation-card">
          <div className="simulation-head">
            <div>
              <span>JSON</span>
              <h3>运行摘要</h3>
            </div>
          </div>
          <p>记录当前页面参数和计算结果，便于会后复盘演示口径。</p>
          <button
            onClick={() =>
              downloadTextFile(
                "demo_simulated_run_summary.json",
                buildRunSummaryJson(props),
                "application/json"
              )
            }
            type="button"
          >
            下载运行摘要
          </button>
        </article>
      </div>
    </section>
  );
}
