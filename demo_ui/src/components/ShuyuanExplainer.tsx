import type { ShuyuanFactor } from "../domain/shuyuan";
import { formatNumber } from "../utils/formatters";

type ShuyuanExplainerProps = {
  factor: ShuyuanFactor;
};

export function ShuyuanExplainer({ factor }: ShuyuanExplainerProps) {
  return (
    <section className="section feature-band" aria-labelledby="shuyuan-explainer-title">
      <div className="section-heading">
        <p className="eyebrow">数元结构说明</p>
        <h2 id="shuyuan-explainer-title">数元说文解字</h2>
        <p>
          将一个医疗字段数元拆成场景、因子、属性、关联关系和应用语义，帮助业务方理解为什么它有价值。
        </p>
      </div>
      <div className="explainer-layout">
        <article className="explainer-primary">
          <span>数元名称</span>
          <h3>{factor.name}</h3>
          <p>{factor.weightRationale}</p>
          <div className="pill-row" aria-label="数元因子标签">
            <span>{factor.scenarioName}</span>
            <span>{factor.factorGroup}</span>
            <span>模拟样例</span>
          </div>
        </article>
        <dl className="explainer-grid">
          <div>
            <dt>所属场景</dt>
            <dd>{factor.scenarioName}</dd>
          </div>
          <div>
            <dt>构成：场景与因子</dt>
            <dd>
              {factor.scenarioName} / {factor.factorGroup}
            </dd>
          </div>
          <div>
            <dt>拼音与声调：因子属性与分类</dt>
            <dd>{factor.factorAttribute}</dd>
          </div>
          <div>
            <dt>偏旁部首：关联因子</dt>
            <dd>{factor.relatedFactors.join("、")}</dd>
          </div>
          <div>
            <dt>可组成词语：实际应用</dt>
            <dd>{factor.applications.join("、")}</dd>
          </div>
          <div>
            <dt>基础数元</dt>
            <dd>{formatNumber(factor.baseShuyuan)}</dd>
          </div>
          <div>
            <dt>场景系数</dt>
            <dd>{factor.scenarioCoefficient.toFixed(2)}</dd>
          </div>
          <div>
            <dt>质量调整因子</dt>
            <dd>{factor.qualityAdjustmentFactor.toFixed(2)}</dd>
          </div>
          <div>
            <dt>最终数元消耗</dt>
            <dd>{formatNumber(factor.finalShuyuanCost)}</dd>
          </div>
          <div>
            <dt>演示数据说明</dt>
            <dd>
              当前页面使用模拟字段、模拟质量因子和模拟收益池。
              不包含真实患者信息，不代表最终合同分成。
              <details className="technical-note compact">
                <summary>技术备注</summary>
                <small>
                  assumptions: {factor.assumptions.join("；")}；demo source:{" "}
                  {factor.demoSource}
                </small>
              </details>
            </dd>
          </div>
        </dl>
      </div>
    </section>
  );
}
