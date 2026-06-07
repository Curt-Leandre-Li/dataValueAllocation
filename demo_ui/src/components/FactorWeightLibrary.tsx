import type { ShuyuanFactor } from "../domain/shuyuan";

type FactorWeightLibraryProps = {
  factors: ShuyuanFactor[];
};

export function FactorWeightLibrary({ factors }: FactorWeightLibraryProps) {
  return (
    <section className="section" aria-labelledby="factor-library-title">
      <div className="section-heading">
        <p className="eyebrow">因子权重库</p>
        <h2 id="factor-library-title">高质量医疗数元因子权重库</h2>
        <p>
          按场景、因子组和字段展示基础数元、场景系数、质量调整因子和演示依据。
        </p>
      </div>
      <div className="factor-library">
        {factors.map((factor) => (
          <article className="factor-row" key={factor.id}>
            <div>
              <span>场景</span>
              <strong>{factor.scenarioName}</strong>
              <small>{factor.factorGroup}</small>
            </div>
            <div>
              <span>字段/因子</span>
              <strong>{factor.fieldName}</strong>
              <small>{factor.name}</small>
            </div>
            <div className="factor-values" aria-label={`${factor.name} 数元参数`}>
              <span>基础数元 {factor.baseShuyuan}</span>
              <span>场景系数 {factor.scenarioCoefficient.toFixed(2)}</span>
              <span>质量调整因子 {factor.qualityAdjustmentFactor.toFixed(2)}</span>
            </div>
            <div>
              <span>权重说明</span>
              <p>{factor.weightRationale}</p>
              <div className="demo-evidence">
                <strong>演示依据：</strong>
                <span>专家假设 + 模拟样例数据</span>
                <small>当前不包含真实患者检测结果</small>
              </div>
              <details className="technical-note">
                <summary>技术备注</summary>
                <small>
                  依据级别：{factor.evidenceLevel} / 来源类型：{factor.sourceType} /
                  演示数据：{String(factor.isDemoData)}
                </small>
              </details>
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}
