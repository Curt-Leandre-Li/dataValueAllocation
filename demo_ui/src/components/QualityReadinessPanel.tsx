import type { QualityReadinessItem } from "../types";

type QualityReadinessPanelProps = {
  items: QualityReadinessItem[];
};

export function QualityReadinessPanel({ items }: QualityReadinessPanelProps) {
  return (
    <div className="quality-panel">
      {items.map((item) => (
        <article key={item.label}>
          <span>{item.status}</span>
          <h3>{item.label}</h3>
          <p>{item.note}</p>
        </article>
      ))}
    </div>
  );
}
