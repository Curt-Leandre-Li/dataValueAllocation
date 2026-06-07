import type { ScenarioHeatmapItem } from "../domain/shuyuan";
import { formatNumber } from "../utils/formatters";

type ScenarioHeatmapProps = {
  selectedShuyuanName: string;
  items: ScenarioHeatmapItem[];
  maxInvocationCount: number;
};

export function ScenarioHeatmap({
  selectedShuyuanName,
  items,
  maxInvocationCount,
}: ScenarioHeatmapProps) {
  return (
    <section className="section feature-band" aria-labelledby="scenario-heatmap-title">
      <div className="section-heading">
        <p className="eyebrow">场景热度</p>
        <h2 id="scenario-heatmap-title">数元场景热度图谱</h2>
        <p>
          selected Shuyuan：{selectedShuyuanName}。场景按调用量从高频到长尾排序。
        </p>
      </div>
      <div className="heatmap-list">
        {items.map((item, index) => (
          <article className="heatmap-row" key={item.scenarioId}>
            <div className="heatmap-rank">#{index + 1}</div>
            <div className="heatmap-main">
              <div className="heatmap-label">
                <strong>{item.scenarioName}</strong>
                <span>{item.demandIntensity}</span>
              </div>
              <div className="heatmap-bar-track">
                <div
                  className="heatmap-bar-fill"
                  style={{
                    width: `${(item.invocationCount / maxInvocationCount) * 100}%`,
                  }}
                />
              </div>
            </div>
            <div className="heatmap-stat">
              <strong>{formatNumber(item.invocationCount)}</strong>
              <span>调用次数</span>
            </div>
            <div className="heatmap-stat">
              <strong>{item.shuyuanConsumptionMultiplier.toFixed(2)}x</strong>
              <span>数元消耗倍率</span>
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}
