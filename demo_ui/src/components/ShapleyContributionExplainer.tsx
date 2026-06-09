import type { ShapleyBusinessDemo } from "../domain/allocation";

type ShapleyContributionExplainerProps = {
  demo: ShapleyBusinessDemo;
};

const explanationSteps = [
  {
    title: "看数据组合",
    copy: "比较 A、B、C 单独参与、两两组合、三方共同参与时的项目效用。",
  },
  {
    title: "算边际增量",
    copy: "观察某一家医院加入前后，整体效用增加了多少。",
  },
  {
    title: "分来源方收益池",
    copy: "DAUS 把平均边际贡献转成贡献占比，再作为来源方收益池模拟分配的依据。",
  },
];

export function ShapleyContributionExplainer({
  demo,
}: ShapleyContributionExplainerProps) {
  return (
    <section className="section shapley-panel" aria-labelledby="shapley-panel-title">
      <div className="section-heading">
        <p className="eyebrow">DAUS 贡献效用评分</p>
        <h2 id="shapley-panel-title">{demo.title}</h2>
        <p>{demo.subtitle}</p>
      </div>

      <article className="shapley-summary">
        <span>核心结论</span>
        <p>{demo.conclusion}</p>
      </article>

      <div className="shapley-step-grid" aria-label="Shapley 贡献测算步骤">
        {explanationSteps.map((step, index) => (
          <article className="shapley-step" key={step.title}>
            <strong>{index + 1}</strong>
            <h3>{step.title}</h3>
            <p>{step.copy}</p>
          </article>
        ))}
      </div>

      <div className="shapley-two-column">
        <article className="shapley-card">
          <h3>参与方与数据内容</h3>
          <div className="participant-card-grid">
            {demo.participants.map((participant) => (
              <div className="participant-card" key={participant.name}>
                <strong>{participant.name}</strong>
                <p>{participant.dataItems.join("、")}</p>
              </div>
            ))}
          </div>
        </article>

        <article className="shapley-card formula-card">
          <h3>DAUS 边际贡献口径</h3>
          <div className="formula-block">
            φᵢ = 参与方 i 在所有加入顺序下的平均边际贡献
          </div>
          <p>
            也就是：同一家医院在不同合作组合里，每次加入后带来的新增价值，取平均值。
          </p>
        </article>
      </div>

      <div className="shapley-table-grid">
        <article className="shapley-card">
          <h3>数据组合带来的项目效用</h3>
          <div className="executive-table" role="table" aria-label="数据组合项目效用">
            <div className="executive-table-row table-head" role="row">
              <span role="columnheader">数据组合</span>
              <span role="columnheader">项目效用</span>
            </div>
            {demo.utilityExamples.map((row) => (
              <div className="executive-table-row" role="row" key={row.name}>
                <span role="cell">{row.name}</span>
                <strong role="cell">{row.utilityValue}</strong>
              </div>
            ))}
          </div>
          <small className="formula-note">公式说明只用于解释，不是页面实时计算。</small>
        </article>

        <article className="shapley-card">
          <h3>DAUS 贡献测算结果</h3>
          <div className="executive-table" role="table" aria-label="DAUS 贡献测算结果">
            <div className="executive-table-row table-head" role="row">
              <span role="columnheader">来源方</span>
              <span role="columnheader">贡献值</span>
              <span role="columnheader">贡献占比</span>
            </div>
            {demo.contributionExamples.map((row) => (
              <div className="executive-table-row three-col" role="row" key={row.name}>
                <span role="cell">{row.name}</span>
                <strong role="cell">{row.contributionValue}</strong>
                <strong role="cell">{row.sharePercent}</strong>
              </div>
            ))}
          </div>
          <p className="table-caption">
            DAUS score 不是上传数据量，而是平均边际贡献形成的贡献效用分。它用于说明每家医院对整体项目效用的相对贡献。
          </p>
        </article>
      </div>

      <article className="shapley-card source-pool-example">
        <div className="source-pool-head">
          <div>
            <h3>来源方收益池分配示例</h3>
            <p>{demo.sourcePoolAssumption}</p>
          </div>
          <span>模拟演示</span>
        </div>
        <div className="executive-table" role="table" aria-label="来源方收益池分配示例">
          <div className="executive-table-row table-head three-col" role="row">
            <span role="columnheader">来源方</span>
            <span role="columnheader">贡献占比</span>
            <span role="columnheader">分配金额</span>
          </div>
          {demo.sourcePoolAllocations.map((row) => (
            <div className="executive-table-row three-col" role="row" key={row.name}>
              <span role="cell">{row.name}</span>
              <strong role="cell">{row.sharePercent}</strong>
              <strong role="cell">{row.allocatedAmount}</strong>
            </div>
          ))}
        </div>
        <p className="distinction-note">{demo.distinctionNote}</p>
        <p className="simulation-notice">{demo.simulationNotice}</p>
      </article>
    </section>
  );
}
