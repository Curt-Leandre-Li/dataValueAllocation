import { useMemo, useState } from "react";
import { ExpertConfigurationPanel } from "./components/ExpertConfigurationPanel";
import { FactorWeightLibrary } from "./components/FactorWeightLibrary";
import { HospitalContributionChart } from "./components/HospitalContributionChart";
import { MetricCard } from "./components/MetricCard";
import { ProcessTimeline } from "./components/ProcessTimeline";
import { QualityReadinessPanel } from "./components/QualityReadinessPanel";
import { ReportDownloadPanel } from "./components/ReportDownloadPanel";
import { RevenueSplitChart } from "./components/RevenueSplitChart";
import { RegistrationBoundaryPanel } from "./components/RegistrationBoundaryPanel";
import { ScenarioSelector } from "./components/ScenarioSelector";
import { ScenarioHeatmap } from "./components/ScenarioHeatmap";
import { ShapleyContributionExplainer } from "./components/ShapleyContributionExplainer";
import { ShuyuanExplainer } from "./components/ShuyuanExplainer";
import { ShuyuanSelector } from "./components/ShuyuanSelector";
import { SimulationComparison } from "./components/SimulationComparison";
import { copy } from "./config/copy";
import { scenarios } from "./config/scenarios";
import { allocationSimulationSchemes } from "./data/allocationSchemes";
import { expertConfigurationDemo } from "./data/expertConfiguration";
import {
  heatmapSelectedShuyuanName,
  scenarioHeatmapItems,
} from "./data/demoScenarios";
import { shapleyContributionDemo } from "./data/shapleyContributionDemo";
import { shuyuanFactorLibrary } from "./data/shuyuanFactors";
import { registrationBoundaryDemo } from "./data/registrationBoundary";
import { calculateScenario } from "./utils/calculations";
import {
  filterFactorsByScenario,
  getFactorForScenario,
  getMaxInvocationCount,
  sortHeatmapByInvocationCount,
} from "./utils/demoDisplay";
import {
  formatCurrency,
  formatDecimalCurrency,
  formatNumber,
} from "./utils/formatters";

function App() {
  const [scenarioId, setScenarioId] = useState(scenarios[0].id);
  const scenario = scenarios.find((item) => item.id === scenarioId) ?? scenarios[0];
  const [recordCount, setRecordCount] = useState(scenario.defaultRecordCount);
  const [shuyuanUnitPrice, setShuyuanUnitPrice] = useState(
    scenario.defaultShuyuanUnitPrice
  );
  const [selectedShuyuanIds, setSelectedShuyuanIds] = useState<Set<string>>(
    () => new Set(scenario.shuyuanItems.map((shuyuanItem) => shuyuanItem.id))
  );

  function selectScenario(nextScenarioId: string) {
    const nextScenario =
      scenarios.find((item) => item.id === nextScenarioId) ?? scenarios[0];
    setScenarioId(nextScenario.id);
    setRecordCount(nextScenario.defaultRecordCount);
    setShuyuanUnitPrice(nextScenario.defaultShuyuanUnitPrice);
    setSelectedShuyuanIds(
      new Set(nextScenario.shuyuanItems.map((shuyuanItem) => shuyuanItem.id))
    );
  }

  function toggleShuyuan(shuyuanId: string) {
    setSelectedShuyuanIds((current) => {
      const next = new Set(current);
      if (next.has(shuyuanId)) {
        next.delete(shuyuanId);
      } else {
        next.add(shuyuanId);
      }
      return next;
    });
  }

  function resetShuyuanSelection() {
    setSelectedShuyuanIds(
      new Set(scenario.shuyuanItems.map((shuyuanItem) => shuyuanItem.id))
    );
  }

  const selectedShuyuanItems = useMemo(
    () =>
      scenario.shuyuanItems.filter((shuyuanItem) =>
        selectedShuyuanIds.has(shuyuanItem.id)
      ),
    [scenario.shuyuanItems, selectedShuyuanIds]
  );
  const calculation = useMemo(
    () =>
      calculateScenario(
        recordCount,
        selectedShuyuanItems,
        shuyuanUnitPrice,
        scenario.hospitals
      ),
    [recordCount, selectedShuyuanItems, scenario.hospitals, shuyuanUnitPrice]
  );
  const selectedFactor = useMemo(
    () => getFactorForScenario(shuyuanFactorLibrary, scenario.id),
    [scenario.id]
  );
  const scenarioFactors = useMemo(
    () => filterFactorsByScenario(shuyuanFactorLibrary, scenario.id),
    [scenario.id]
  );
  const sortedHeatmapItems = useMemo(
    () => sortHeatmapByInvocationCount(scenarioHeatmapItems),
    []
  );
  const maxInvocationCount = useMemo(
    () => getMaxInvocationCount(sortedHeatmapItems),
    [sortedHeatmapItems]
  );

  return (
    <main>
      <section className="hero">
        <nav>
          <span>{copy.page.badge}</span>
          <strong>{copy.page.demoNotice}</strong>
        </nav>
        <div className="hero-layout">
          <div>
            <p className="eyebrow">{copy.page.eyebrow}</p>
            <h1>{copy.page.title}</h1>
            <p className="subtitle">{copy.page.subtitle}</p>
            <p className="demo-notice">{copy.page.demoNotice}</p>
          </div>
          <div className="hero-panel">
            <span>{copy.page.currentScenario}</span>
            <strong>{scenario.name}</strong>
            <small>
              {scenario.defaultRecordShuyuanTotal} {copy.page.defaultShuyuanPerRecord}
            </small>
          </div>
        </div>
      </section>

      <section className="section">
        <div className="section-heading">
          <p className="eyebrow">{copy.scenario.sectionEyebrow}</p>
          <h2>{copy.scenario.title}</h2>
        </div>
        <ScenarioSelector
          defaultTotalSuffix={copy.scenario.defaultTotalSuffix}
          onSelect={selectScenario}
          scenarios={scenarios}
          selectedScenarioId={scenario.id}
        />
      </section>

      <ShuyuanExplainer factor={selectedFactor} />

      <FactorWeightLibrary factors={scenarioFactors} />

      <ExpertConfigurationPanel config={expertConfigurationDemo} />

      <ScenarioHeatmap
        items={sortedHeatmapItems}
        maxInvocationCount={maxInvocationCount}
        selectedShuyuanName={heatmapSelectedShuyuanName}
      />

      <section className="section controls-section">
        <div className="control-card">
          <label htmlFor="record-count">{copy.parameters.recordCount}</label>
          <input
            id="record-count"
            max="5000"
            min="100"
            onChange={(event) => setRecordCount(Number(event.target.value))}
            step="50"
            type="range"
            value={recordCount}
          />
          <strong>
            {formatNumber(recordCount)} {copy.parameters.recordCountUnit}
          </strong>
        </div>
        <div className="control-card">
          <label htmlFor="shuyuan-price">{copy.parameters.shuyuanUnitPrice}</label>
          <input
            id="shuyuan-price"
            min="0"
            onChange={(event) => setShuyuanUnitPrice(Number(event.target.value))}
            step="0.05"
            type="number"
            value={shuyuanUnitPrice}
          />
          <strong>
            {formatDecimalCurrency(shuyuanUnitPrice)} {copy.parameters.shuyuanUnitPriceUnit}
          </strong>
        </div>
        <div className="control-card parameter-summary">
          <span>{copy.parameters.title}</span>
          <strong>
            {copy.parameters.selectedShuyuan}: {selectedShuyuanItems.length}
          </strong>
          <small>{copy.parameters.scarcityCoefficient}: 1.00</small>
          <small>{copy.parameters.modelContributionCoefficient}: 1.00</small>
          <small>{copy.parameters.displayOnly}</small>
          <button onClick={resetShuyuanSelection} type="button">
            {copy.parameters.resetSelection}
          </button>
        </div>
      </section>

      <section className="section">
        <div className="section-heading">
          <p className="eyebrow">{copy.shuyuanCards.eyebrow}</p>
          <h2>{copy.shuyuanCards.title}</h2>
          <p>{copy.shuyuanCards.description}</p>
        </div>
        <ShuyuanSelector
          disabledLabel={copy.shuyuanCards.disabled}
          enabledLabel={copy.shuyuanCards.enabled}
          onToggle={toggleShuyuan}
          selectedShuyuanIds={selectedShuyuanIds}
          shuyuanCostLabel={copy.shuyuanCards.shuyuanCostLabel}
          shuyuanItems={scenario.shuyuanItems}
          typicalFieldLabel={copy.shuyuanCards.typicalField}
        />
      </section>

      <section className="section metrics-grid">
        <MetricCard
          detail={copy.metrics.selectedRecordDetail}
          formatter={formatNumber}
          label={copy.metrics.perRecordShuyuan}
          value={calculation.selectedShuyuanCost}
        />
        <MetricCard
          detail={copy.metrics.totalShuyuanDetail}
          formatter={formatNumber}
          label={copy.metrics.totalShuyuan}
          value={calculation.totalShuyuan}
        />
        <MetricCard
          detail={copy.metrics.estimatedPriceDetail}
          formatter={formatCurrency}
          label={copy.metrics.estimatedPrice}
          value={calculation.estimatedPrice}
        />
        <MetricCard
          detail={copy.metrics.revenueTotalDetail}
          formatter={formatCurrency}
          label={copy.metrics.revenuePoolTotal}
          value={calculation.estimatedPrice}
        />
        <MetricCard
          detail={copy.metrics.sourcePoolDetail}
          formatter={formatCurrency}
          label={copy.metrics.sourcePool}
          value={calculation.pools.sourcePool}
        />
        <MetricCard
          detail={copy.metrics.processorPoolDetail}
          formatter={formatCurrency}
          label={copy.metrics.processorPool}
          value={calculation.pools.processorPool}
        />
        <MetricCard
          detail={copy.metrics.applicationPoolDetail}
          formatter={formatCurrency}
          label={copy.metrics.applicationPool}
          value={calculation.pools.applicationPool}
        />
      </section>

      <ReportDownloadPanel
        calculation={calculation}
        recordCount={recordCount}
        scenario={scenario}
        selectedShuyuanItems={selectedShuyuanItems}
        shuyuanUnitPrice={shuyuanUnitPrice}
      />

      <ShapleyContributionExplainer demo={shapleyContributionDemo} />

      <SimulationComparison schemes={allocationSimulationSchemes} />

      <RegistrationBoundaryPanel boundary={registrationBoundaryDemo} />

      <section className="section revenue-section">
        <div className="section-heading compact">
          <p className="eyebrow">{copy.revenueSplit.eyebrow}</p>
          <h2>{copy.revenueSplit.title}</h2>
        </div>
        <RevenueSplitChart labels={copy.revenueSplit} pools={calculation.pools} />
      </section>

      <section className="section">
        <div className="section-heading compact">
          <p className="eyebrow">{copy.hospital.eyebrow}</p>
          <h2>{copy.hospital.title}</h2>
        </div>
        <HospitalContributionChart
          allocations={calculation.hospitalAllocations}
          labels={copy.hospital}
        />
      </section>

      <section className="section">
        <div className="section-heading compact">
          <p className="eyebrow">{copy.process.eyebrow}</p>
          <h2>{copy.process.title}</h2>
        </div>
        <ProcessTimeline ariaLabel={copy.process.ariaLabel} steps={copy.process.steps} />
      </section>

      <section className="section two-column">
        <div>
          <div className="section-heading compact">
            <p className="eyebrow">{copy.quality.eyebrow}</p>
            <h2>{copy.quality.title}</h2>
            <p>{copy.quality.note}</p>
          </div>
          <QualityReadinessPanel items={scenario.qualityReadiness} />
        </div>
        <aside className="boundary-card">
          <h2>{copy.boundaries.title}</h2>
          <ul>
            {copy.boundaries.items.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </aside>
      </section>
    </main>
  );
}

export default App;
