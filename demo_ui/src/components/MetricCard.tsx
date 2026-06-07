import { useAnimatedNumber } from "../hooks/useAnimatedNumber";

type MetricCardProps = {
  label: string;
  value: number;
  formatter: (value: number) => string;
  detail: string;
};

export function MetricCard({ label, value, formatter, detail }: MetricCardProps) {
  const animatedValue = useAnimatedNumber(value);

  return (
    <article className="metric-card">
      <span>{label}</span>
      <strong>{formatter(animatedValue)}</strong>
      <p>{detail}</p>
    </article>
  );
}
