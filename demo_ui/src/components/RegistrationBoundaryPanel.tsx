import type { RegistrationBoundaryDemo } from "../domain/prd";

type RegistrationBoundaryPanelProps = {
  boundary: RegistrationBoundaryDemo;
};

export function RegistrationBoundaryPanel({
  boundary,
}: RegistrationBoundaryPanelProps) {
  return (
    <section
      className="section c3f-panel registration-boundary-panel"
      aria-labelledby="registration-boundary-title"
    >
      <div className="section-heading">
        <p className="eyebrow">PRD 流程边界</p>
        <h2 id="registration-boundary-title">{boundary.title}</h2>
        <p>{boundary.summary}</p>
      </div>

      <div className="registration-grid">
        {boundary.items.map((item) => (
          <article className="registration-card" key={item.title}>
            <div className="card-heading-row">
              <h3>{item.title}</h3>
              <span>{item.demoStatus}</span>
            </div>
            <p>{item.prdRequirement}</p>
            <strong>{item.localDemoHandling}</strong>
          </article>
        ))}
      </div>

      <aside className="registration-notes" aria-label="资源与合规登记说明">
        {boundary.notes.map((note) => (
          <p key={note}>{note}</p>
        ))}
      </aside>
    </section>
  );
}
