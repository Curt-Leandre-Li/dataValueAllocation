import type { ExpertConfigurationDemo } from "../domain/prd";

type ExpertConfigurationPanelProps = {
  config: ExpertConfigurationDemo;
};

export function ExpertConfigurationPanel({
  config,
}: ExpertConfigurationPanelProps) {
  return (
    <section
      className="section c3f-panel expert-configuration-panel"
      aria-labelledby="expert-configuration-title"
    >
      <div className="section-heading">
        <p className="eyebrow">PRD 专家配置</p>
        <h2 id="expert-configuration-title">{config.title}</h2>
        <p>{config.summary}</p>
      </div>

      <div className="c3f-callout">
        <strong>演示状态：{config.demoStatus}</strong>
        <span>专家估算 / 模拟样例，不包含真实患者信息。</span>
      </div>

      <div className="expert-config-grid">
        <article className="expert-card wide-card">
          <div className="card-heading-row">
            <h3>基础数元映射</h3>
            <span>专家维护</span>
          </div>
          <div className="expert-table" role="table" aria-label="基础数元映射">
            <div className="expert-table-row table-head" role="row">
              <span role="columnheader">标准字段</span>
              <span role="columnheader">基础数元</span>
              <span role="columnheader">配置说明</span>
            </div>
            {config.baseMappings.map((mapping) => (
              <div className="expert-table-row" role="row" key={mapping.fieldCode}>
                <span role="cell">
                  <strong>{mapping.fieldName}</strong>
                  <small>{mapping.configuredBy}</small>
                </span>
                <strong role="cell">{mapping.baseShuyuan}</strong>
                <span role="cell">{mapping.rationale}</span>
              </div>
            ))}
          </div>
        </article>

        <article className="expert-card">
          <div className="card-heading-row">
            <h3>场景系数矩阵</h3>
            <span>专家估算</span>
          </div>
          <div className="coefficient-list">
            {config.scenarioCoefficients.map((coefficient) => (
              <div className="coefficient-row" key={coefficient.scenarioName}>
                <div>
                  <strong>{coefficient.scenarioName}</strong>
                  <small>{coefficient.factorGroup}</small>
                </div>
                <span>{coefficient.coefficient.toFixed(2)}</span>
                <p>{coefficient.rationale}</p>
              </div>
            ))}
          </div>
        </article>

        <article className="expert-card">
          <div className="card-heading-row">
            <h3>质量因子分档</h3>
            <span>待产品确认</span>
          </div>
          <div className="quality-band-list">
            {config.qualityFactorPolicy.map((band) => (
              <div className="quality-band-row" key={band.scoreRange}>
                <span>{band.scoreRange}</span>
                <strong>{band.factor}</strong>
                <small>{band.prdBasis}</small>
                <p>{band.approvalStatus}</p>
              </div>
            ))}
          </div>
        </article>
      </div>

      <details className="technical-note prd-note">
        <summary>技术备注</summary>
        <ul>
          {config.notes.map((note) => (
            <li key={note}>{note}</li>
          ))}
        </ul>
      </details>
    </section>
  );
}
