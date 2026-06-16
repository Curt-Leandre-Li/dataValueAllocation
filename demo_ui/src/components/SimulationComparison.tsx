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
    return "DAUS 边际贡献评分方案";
  }
  return scheme.schemeName;
}

function getStatusDisplay(status: DemoAllocationScheme["status"]) {
  return status === "applicable" ? "可计算" : "输入不足 / 暂不计算";
}

function getNotApplicableReasonDisplay(scheme: DemoAllocationScheme) {
  if (scheme.schemeId === "shapley_simulation") {
    return "缺少字段级边际贡献输入";
  }
  return scheme.notApplicableReason || "当前输入不足";
}

function getAssumptionDisplay(scheme: DemoAllocationScheme) {
  if (scheme.schemeId === "weighted_contribution") {
    return ["使用后端返回的公开参与方贡献值。"];
  }
  if (scheme.schemeId === "contract_ratio") {
    return ["使用本地演示场景中的显式合同约定比例。"];
  }
  if (scheme.schemeId === "shapley_simulation") {
    if (scheme.status === "applicable") {
      return scheme.assumptions;
    }
    return ["需要字段级边际贡献输入，当前不补造 DAUS Shapley 结果。"];
  }
  return scheme.assumptions;
}

export function SimulationComparison({ schemes }: SimulationComparisonProps) {
  return (
    <section className="section" aria-labelledby="simulation-comparison-title">
      <div className="section-heading">
        <p className="eyebrow">分配模拟</p>
        <h2 id="simulation-comparison-title">多方案收益分配对比</h2>
        <p>
          对比 DAUS 贡献效用评分、合同约定和边际贡献测算三类思路。正式结果不足时，只说明原因，不补造分配结果。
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
                <strong>当前正式分配结果暂不计算 DAUS Shapley。</strong>
                <span>原因：{getNotApplicableReasonDisplay(scheme)}。</span>
                <span>上方提供一组模拟样例，用于解释 DAUS 如何把边际贡献转成贡献权重。</span>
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
                    <span role="columnheader">调整数元 / DAUS score</span>
                    <span role="columnheader">分配金额</span>
                    <span role="columnheader">贡献占比</span>
                  </div>
                  {scheme.allocations.map((allocation) => (
                    <div className="allocation-row" role="row" key={allocation.participantId}>
                      <span role="cell">{allocation.participantName}</span>
                      <small role="cell">
                        {allocation.dausScore === undefined
                          ? "合同约定比例"
                          : `${allocation.adjustedShuyuan?.toFixed(0)} / ${allocation.dausScore.toFixed(0)}`}
                      </small>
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
            <ul className="assumption-list" aria-label={`${getSchemeDisplayTitle(scheme)}说明`}>
              {getAssumptionDisplay(scheme).map((assumption) => (
                <li key={assumption}>{assumption}</li>
              ))}
            </ul>
          </article>
        ))}
      </div>
    </section>
  );
}
