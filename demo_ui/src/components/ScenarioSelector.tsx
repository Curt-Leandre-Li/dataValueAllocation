import type { ScenarioDefinition } from "../types";

type ScenarioSelectorProps = {
  scenarios: ScenarioDefinition[];
  selectedScenarioId: string;
  onSelect: (scenarioId: string) => void;
  defaultTotalSuffix: string;
};

export function ScenarioSelector({
  scenarios,
  selectedScenarioId,
  onSelect,
  defaultTotalSuffix,
}: ScenarioSelectorProps) {
  return (
    <div className="scenario-grid" role="radiogroup" aria-label="医疗应用场景">
      {scenarios.map((scenario) => (
        <button
          className={scenario.id === selectedScenarioId ? "selected" : ""}
          key={scenario.id}
          onClick={() => onSelect(scenario.id)}
          type="button"
        >
          <span>{scenario.name}</span>
          <small>{scenario.subtitle}</small>
          <strong>
            {scenario.defaultRecordShuyuanTotal} {defaultTotalSuffix}
          </strong>
        </button>
      ))}
    </div>
  );
}
