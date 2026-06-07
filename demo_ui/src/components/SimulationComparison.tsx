import type { DemoAllocationScheme } from "../domain/allocation";
import { getSchemeTotalAllocated } from "../utils/demoDisplay";
import { formatCurrency } from "../utils/formatters";

type SimulationComparisonProps = {
  schemes: DemoAllocationScheme[];
};

function getSchemeDisplayTitle(scheme: DemoAllocationScheme) {
  if (scheme.schemeId === "weighted_contribution") {
    return "加权贡献方案";
  }
  if (scheme.schemeId === "contract_ratio") {
    return "合同约定比例方案";
  }
  if (scheme.schemeId === "shapley_simulation") {
    return "Shapley 边际贡献方案";
  }
  return scheme.schemeName;
}

function getStatusDisplay(status: DemoAllocationScheme["status"]) {
  return status === "applicable" ? "可计算" : "输入不足 / 暂不计算";
}

export function SimulationComparison({ schemes }: SimulationComparisonProps) {
  return (
    <section className="section" aria-labelledby="simulation-comparison-title">
      <div className="section-heading">
        <p className="eyebrow">分配模拟</p>
        <h2 id="simulation-comparison-title">多方案收益分配对比</h2>
        <p>
          对比贡献占比、合同约定和边际贡献测算三类思路。正式结果不足时，只说明原因，不补造分配结果。
        </p>
      </div>
      <div className="simulation-grid">
        {schemes.map((scheme) => (
          <article className="simulation-card" key={scheme.schemeId}>
            <div className="simulation-head">
              <div>
                <span>分配口径</span>
                <h3>{getSchemeDisplayTitle(scheme)}</h3>
              </div>
              <strong className={scheme.status === "applicable" ? "status-ok" : "status-warn"}>
                {getStatusDisplay(scheme.status)}
              </strong>
            </div>
            {scheme.status === "not_applicable" ? (
              <div className="not-applicable">
                <strong>当前正式分配结果暂不计算 Shapley。</strong>
                <span>原因：缺少字段级边际贡献输入。</span>
                <span>上方提供一组模拟样例，用于解释 Shapley 如何作为贡献测算基础。</span>
                <small>技术状态：not_applicable</small>
              </div>
            ) : (
              <>
                <div
                  className="allocation-table"
                  role="table"
                  aria-label={getSchemeDisplayTitle(scheme)}
                >
                  <div className="allocation-row allocation-header" role="row">
                    <span role="columnheader">来源方</span>
                    <span role="columnheader">分配金额</span>
                    <span role="columnheader">贡献占比</span>
                  </div>
                  {scheme.allocations.map((allocation) => (
                    <div className="allocation-row" role="row" key={allocation.participantId}>
                      <span role="cell">{allocation.participantName}</span>
                      <strong role="cell">{formatCurrency(allocation.allocatedAmount)}</strong>
                      <small role="cell">
                        {allocation.contributionValue
                          ? `${allocation.sharePercent?.toFixed(0)}% 贡献占比`
                          : `${allocation.sharePercent?.toFixed(0)}% 合同约定比例`}
                      </small>
                    </div>
                  ))}
                </div>
                <div className="simulation-total">
                  <span>合计分配</span>
                  <strong>{formatCurrency(getSchemeTotalAllocated(scheme))}</strong>
                </div>
              </>
            )}
            <ul className="assumption-list" aria-label={`${scheme.schemeName} assumptions`}>
              {scheme.assumptions.map((assumption) => (
                <li key={assumption}>{assumption}</li>
              ))}
            </ul>
          </article>
        ))}
      </div>
    </section>
  );
}
