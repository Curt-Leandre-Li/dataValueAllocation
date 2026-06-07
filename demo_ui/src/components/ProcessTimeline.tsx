type ProcessTimelineProps = {
  steps: string[];
  ariaLabel: string;
};

export function ProcessTimeline({ steps, ariaLabel }: ProcessTimelineProps) {
  return (
    <ol className="timeline" aria-label={ariaLabel}>
      {steps.map((step) => (
        <li key={step}>{step}</li>
      ))}
    </ol>
  );
}
