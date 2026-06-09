import { useEffect, useMemo, useState, type ReactNode } from "react";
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
import {
  buildAllocationSimulationRequest,
  emptyBackendCalculation,
  fetchAllocationSimulation,
  mapAllocationSimulationResponse,
  type BackendSimulationView,
} from "./api/allocationSimulation";
import { copy } from "./config/copy";
import { scenarios } from "./config/scenarios";
import { expertConfigurationDemo } from "./data/expertConfiguration";
import {
  heatmapSelectedShuyuanName,
  scenarioHeatmapItems,
} from "./data/demoScenarios";
import { shapleyContributionDemo } from "./data/shapleyContributionDemo";
import { shuyuanFactorLibrary } from "./data/shuyuanFactors";
import { registrationBoundaryDemo } from "./data/registrationBoundary";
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

type BackendStatus = "loading" | "ready" | "unavailable";
type PlatformModuleId =
  | "overview"
  | "shuyuan"
  | "quality"
  | "allocation"
  | "reports"
  | "audit";

const platformModules = [
  {
    id: "overview",
    label: "项目总览",
    title: "平台总览",
    subtitle: "查看本地联调状态、当前项目摘要和演示边界。",
    workflowSteps: ["项目准备", "场景确认", "模块联调", "查看结果", "导出材料"],
    currentStep: 2,
  },
  {
    id: "shuyuan",
    label: "数元计量",
    title: "数元计量工作台",
    subtitle: "选择医疗应用场景，调整数元组合，查看数元因子和场景热度。",
    workflowSteps: ["准备输入", "选择场景", "配置数元", "查看因子", "进入模拟"],
    currentStep: 2,
  },
  {
    id: "quality",
    label: "质量评估",
    title: "质量评估工作台",
    subtitle: "展示七类质量维度、质量因子分档和专家配置说明。",
    workflowSteps: ["评估准备", "指标评分", "质量分档", "因子说明", "结果评审"],
    currentStep: 2,
  },
  {
    id: "allocation",
    label: "分配模拟",
    title: "分配模拟工作台",
    subtitle: "运行本地后端分配模拟，比较 DAUS 贡献效用、合同约定比例和 Shapley 输入状态。",
    workflowSteps: ["准备输入", "运行模拟", "查看结果", "处理不足", "导出材料"],
    currentStep: 1,
  },
  {
    id: "reports",
    label: "报告中心",
    title: "报告中心工作台",
    subtitle: "下载本地演示报告、分配结果和运行摘要，用于会后复盘。",
    workflowSteps: ["选择材料", "生成摘要", "导出报告", "复核边界", "归档说明"],
    currentStep: 2,
  },
  {
    id: "audit",
    label: "审计日志",
    title: "审计日志工作台",
    subtitle: "查看资源登记边界、输入充分性、后端状态和本地演示不可用项。",
    workflowSteps: ["登记边界", "输入检查", "计算留痕", "报告导出", "人工确认"],
    currentStep: 1,
  },
] satisfies Array<{
  id: PlatformModuleId;
  label: string;
  title: string;
  subtitle: string;
  workflowSteps: string[];
  currentStep: number;
}>;

function getBackendStatusText(status: BackendStatus) {
  if (status === "ready") {
    return "可用";
  }
  if (status === "loading") {
    return "请求中";
  }
  return "未就绪";
}

function getDataDisclosureText(dataDisclosure: string) {
  if (dataDisclosure === "local_demo_api_only_no_real_patient_data") {
    return "本地演示数据，不含真实患者信息";
  }
  if (dataDisclosure) {
    return "演示数据，不含真实患者信息";
  }
  return "演示数据，不含真实患者信息";
}

function getBackendStatusDetail(
  status: BackendStatus,
  dataDisclosure: string,
  error: string
) {
  if (status === "ready") {
    return `本地后端已返回分配模拟结果。${getDataDisclosureText(dataDisclosure)}。`;
  }
  if (status === "loading") {
    return "正在请求本地 demo API 计算分配模拟结果。";
  }
  return `本地后端未就绪，当前不展示静态分配结果。${error ? `错误：${error}` : ""}`;
}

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
  const [backendStatus, setBackendStatus] = useState<BackendStatus>("loading");
  const [backendError, setBackendError] = useState("");
  const [backendSimulation, setBackendSimulation] = useState<BackendSimulationView>({
    calculation: emptyBackendCalculation,
    schemes: [],
    dataDisclosure: "",
  });
  const [activeModule, setActiveModule] = useState<PlatformModuleId>("overview");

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
  useEffect(() => {
    const controller = new AbortController();
    setBackendStatus("loading");
    setBackendError("");

    const request = buildAllocationSimulationRequest({
      scenario,
      recordCount,
      selectedShuyuanItems,
      shuyuanUnitPrice,
    });

    fetchAllocationSimulation(request, controller.signal)
      .then((response) => {
        setBackendSimulation(mapAllocationSimulationResponse(response));
        setBackendStatus("ready");
      })
      .catch((error: unknown) => {
        if (controller.signal.aborted) {
          return;
        }
        setBackendSimulation({
          calculation: emptyBackendCalculation,
          schemes: [],
          dataDisclosure: "",
        });
        setBackendStatus("unavailable");
        setBackendError(error instanceof Error ? error.message : "本地后端未返回结果");
      });

    return () => controller.abort();
  }, [recordCount, scenario, selectedShuyuanItems, shuyuanUnitPrice]);

  const calculation = backendSimulation.calculation;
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
  const shapleyScheme = backendSimulation.schemes.find(
    (scheme) => scheme.schemeId === "shapley_simulation"
  );
  const backendStatusText = getBackendStatusText(backendStatus);
  const backendStatusDetail = getBackendStatusDetail(
    backendStatus,
    backendSimulation.dataDisclosure,
    backendError
  );
  const activeModuleItem =
    platformModules.find((moduleItem) => moduleItem.id === activeModule) ??
    platformModules[0];

  const backendInsightCard = (
    <div className="diagnostic-card">
      <span>后端状态</span>
      <strong>{backendStatusText}</strong>
      <p>{backendStatusDetail}</p>
    </div>
  );

  const inputSufficiencyCard = (
    <div className="diagnostic-card">
      <span>输入充分性</span>
      <strong>{shapleyScheme?.status === "not_applicable" ? "部分不足" : "可模拟"}</strong>
      <p>DAUS Shapley 测算需要字段级边际贡献输入。当前缺少字段级边际贡献输入，不补造结果。</p>
    </div>
  );

  const boundaryInsightCard = (
    <div className="diagnostic-card">
      <span>演示边界</span>
      <ul>
        {copy.boundaries.items.slice(0, 4).map((item) => (
          <li key={item}>{item}</li>
        ))}
      </ul>
    </div>
  );

  const scenarioSelectionPanel = (
    <div className="workbench-panel scenario-panel">
      <div className="panel-head">
        <h3>{copy.scenario.title}</h3>
        <span>
          {scenario.defaultRecordShuyuanTotal} {copy.page.defaultShuyuanPerRecord}
        </span>
      </div>
      <ScenarioSelector
        defaultTotalSuffix={copy.scenario.defaultTotalSuffix}
        onSelect={selectScenario}
        scenarios={scenarios}
        selectedScenarioId={scenario.id}
      />
    </div>
  );

  const parameterControlPanel = (
    <div className="workbench-panel input-panel">
      <div className="panel-head">
        <h3>模拟输入</h3>
        <span>{selectedShuyuanItems.length} 项数元</span>
      </div>
      <div className="platform-controls">
        <label htmlFor="record-count">
          <span>{copy.parameters.recordCount}</span>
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
        </label>
        <label htmlFor="shuyuan-price">
          <span>{copy.parameters.shuyuanUnitPrice}</span>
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
        </label>
        <div className="input-summary">
          <span>{copy.parameters.selectedShuyuan}</span>
          <strong>{selectedShuyuanItems.length}</strong>
          <small>{copy.parameters.displayOnly}</small>
        </div>
      </div>
    </div>
  );

  const shuyuanInputPanel = (
    <div className="workbench-panel input-panel">
      <div className="panel-head">
        <h3>输入配置</h3>
        <span>{selectedShuyuanItems.length} 项数元</span>
      </div>
      <div className="platform-controls">
        <label htmlFor="metering-record-count">
          <span>{copy.parameters.recordCount}</span>
          <input
            id="metering-record-count"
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
        </label>
        <label htmlFor="metering-shuyuan-price">
          <span>{copy.parameters.shuyuanUnitPrice}</span>
          <input
            id="metering-shuyuan-price"
            min="0"
            onChange={(event) => setShuyuanUnitPrice(Number(event.target.value))}
            step="0.05"
            type="number"
            value={shuyuanUnitPrice}
          />
          <strong>
            {formatDecimalCurrency(shuyuanUnitPrice)} {copy.parameters.shuyuanUnitPriceUnit}
          </strong>
        </label>
        <div className="input-summary">
          <span>{copy.parameters.selectedShuyuan}</span>
          <strong>{selectedShuyuanItems.length}</strong>
          <small>{copy.parameters.displayOnly}</small>
        </div>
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
    </div>
  );

  const revenueOverviewPanel = (
    <div className="workbench-panel result-panel">
      <div className="panel-head">
        <h3>收益池总览</h3>
        <span>30 / 40 / 30</span>
      </div>
      <div className="kpi-grid">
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
      </div>
      <RevenueSplitChart labels={copy.revenueSplit} pools={calculation.pools} />
    </div>
  );

  function renderModuleHeading(
    moduleId: PlatformModuleId,
    eyebrow: string,
    title: string,
    description: string,
    action?: ReactNode
  ) {
    return (
      <div className="workbench-heading">
        <div>
          <p className="eyebrow">{eyebrow}</p>
          <span className="module-current-label">当前任务</span>
          <h2 id={`${moduleId}-title`}>{title}</h2>
          <p>{description}</p>
        </div>
        {action}
      </div>
    );
  }

  function renderActiveModule() {
    switch (activeModule) {
      case "overview":
        return (
          <>
            <section className="workbench-main" aria-labelledby="overview-title">
              {renderModuleHeading(
                "overview",
                "任务工作区",
                "平台总览",
                "查看当前项目、场景、后端联通状态和本地演示边界。"
              )}
              <div className="workbench-panel">
                <div className="module-summary-grid">
                  <article>
                    <span>当前场景</span>
                    <strong>{scenario.name}</strong>
                    <p>{formatNumber(recordCount)} 例 / {selectedShuyuanItems.length} 项数元</p>
                  </article>
                  <article>
                    <span>后端联调</span>
                    <strong>{backendStatusText}</strong>
                    <p>仅请求本地 demo API，不连接外部系统。</p>
                  </article>
                  <article>
                    <span>演示材料</span>
                    <strong>可导出</strong>
                    <p>报告中心提供 Markdown、CSV、JSON 三类材料。</p>
                  </article>
                </div>
              </div>
              <div className="workbench-panel">
                <div className="panel-head">
                  <h3>{copy.process.title}</h3>
                  <span>本地演示流程</span>
                </div>
                <ProcessTimeline ariaLabel={copy.process.ariaLabel} steps={copy.process.steps} />
              </div>
            </section>
            <aside className="module-insight-panel" aria-label="模块诊断侧栏">
              {backendInsightCard}
              <div className="diagnostic-card">
                <span>下一步动作</span>
                <strong>进入数元计量或分配模拟</strong>
                <p>先调整数元组合，再切换到分配模拟查看后端返回结果。</p>
                <div className="module-action-row">
                  <button onClick={() => setActiveModule("shuyuan")} type="button">数元计量</button>
                  <button onClick={() => setActiveModule("allocation")} type="button">分配模拟</button>
                </div>
              </div>
              {boundaryInsightCard}
            </aside>
          </>
        );

      case "shuyuan":
        return (
          <>
            <section className="workbench-main" aria-labelledby="shuyuan-title">
              {renderModuleHeading(
                "shuyuan",
                "任务工作区",
                "数元计量工作台",
                "选择场景、配置数元组合，并查看数元因子解释。"
              )}
              {scenarioSelectionPanel}
              {shuyuanInputPanel}
              <ShuyuanExplainer factor={selectedFactor} />
              <FactorWeightLibrary factors={scenarioFactors} />
              <ScenarioHeatmap
                items={sortedHeatmapItems}
                maxInvocationCount={maxInvocationCount}
                selectedShuyuanName={heatmapSelectedShuyuanName}
              />
            </section>
            <aside className="module-insight-panel" aria-label="模块诊断侧栏">
              <div className="diagnostic-card">
                <span>计量公式</span>
                <strong>基础数元 × 场景系数 × 质量调整因子</strong>
                <p>数元计量是分配信号准备，不是生产定价或最终合同分成。</p>
              </div>
              <div className="diagnostic-card">
                <span>当前选择</span>
                <strong>{selectedShuyuanItems.length} 项数元</strong>
                <p>选择结果将用于本地 demo API 的分配模拟请求组装。</p>
              </div>
              <div className="diagnostic-card">
                <span>下一步动作</span>
                <strong>进入分配模拟</strong>
                <p>完成数元选择后，查看后端返回的收益池和多方案对比。</p>
              </div>
            </aside>
          </>
        );

      case "quality":
        return (
          <>
            <section className="workbench-main" aria-labelledby="quality-title">
              {renderModuleHeading(
                "quality",
                "任务工作区",
                "质量评估工作台",
                "展示质量维度、质量因子分档和专家配置，不把质量字段写入公开分配输入。"
              )}
              <div className="workbench-panel">
                <div className="panel-head">
                  <h3>{copy.quality.title}</h3>
                  <span>七类一级指标</span>
                </div>
                <p className="module-note">{copy.quality.note}</p>
                <QualityReadinessPanel items={scenario.qualityReadiness} />
              </div>
              <ExpertConfigurationPanel config={expertConfigurationDemo} />
            </section>
            <aside className="module-insight-panel" aria-label="模块诊断侧栏">
              <div className="diagnostic-card">
                <span>质量因子</span>
                <strong>上游计量说明</strong>
                <p>质量评估可形成显式质量调整因子，但不得作为隐藏 metadata 评分通道。</p>
              </div>
              <div className="diagnostic-card">
                <span>分配边界</span>
                <strong>不进入公开分配输入</strong>
                <p>公开分配输入不增加质量评分字段，也不把质量作为隐藏分配权重。</p>
              </div>
              {boundaryInsightCard}
            </aside>
          </>
        );

      case "allocation":
        return (
          <>
            <section className="workbench-main" aria-labelledby="allocation-title">
              {renderModuleHeading(
                "allocation",
                "任务工作区",
                `分配模拟工作台 / ${scenario.name}`,
                "运行后端模拟、比较分配方案，并保留输入不足的诊断说明。",
                <button onClick={resetShuyuanSelection} type="button">
                  {copy.parameters.resetSelection}
                </button>
              )}
              {scenarioSelectionPanel}
              {parameterControlPanel}
              {revenueOverviewPanel}
              <div className="workbench-panel comparison-panel">
                <div className="panel-head">
                  <h3>方案对比</h3>
                  <span>后端结果驱动</span>
                </div>
                <SimulationComparison schemes={backendSimulation.schemes} />
              </div>
              <div className="workbench-panel source-panel">
                <div className="panel-head">
                  <h3>{copy.hospital.title}</h3>
                  <span>{copy.hospital.allocationShare}</span>
                </div>
                <HospitalContributionChart
                  allocations={calculation.hospitalAllocations}
                  labels={copy.hospital}
                />
              </div>
              <ShapleyContributionExplainer demo={shapleyContributionDemo} />
            </section>
            <aside className="module-insight-panel" aria-label="模块诊断侧栏">
              {backendInsightCard}
              {inputSufficiencyCard}
              <div className="diagnostic-card">
                <span>下一步动作</span>
                <strong>补充字段级模型贡献估计</strong>
                <p>补齐后可进入 DAUS Shapley 测算；未补齐时继续展示加权贡献和合同约定比例方案。</p>
              </div>
            </aside>
          </>
        );

      case "reports":
        return (
          <>
            <section className="workbench-main" aria-labelledby="reports-title">
              {renderModuleHeading(
                "reports",
                "任务工作区",
                "报告中心工作台",
                "导出演示报告、分配结果和运行摘要，便于会议复盘。"
              )}
              <ReportDownloadPanel
                calculation={calculation}
                recordCount={recordCount}
                scenario={scenario}
                selectedShuyuanItems={selectedShuyuanItems}
                shuyuanUnitPrice={shuyuanUnitPrice}
              />
              <div className="workbench-panel">
                <div className="panel-head">
                  <h3>{copy.process.title}</h3>
                  <span>材料生成路径</span>
                </div>
                <ProcessTimeline ariaLabel={copy.process.ariaLabel} steps={copy.process.steps} />
              </div>
            </section>
            <aside className="module-insight-panel" aria-label="模块诊断侧栏">
              <div className="diagnostic-card">
                <span>报告材料</span>
                <strong>Markdown / CSV / JSON</strong>
                <p>下载内容仅为本地演示材料，不代表最终合同确认书。</p>
              </div>
              <div className="diagnostic-card">
                <span>数据披露</span>
                <strong>{getDataDisclosureText(backendSimulation.dataDisclosure)}</strong>
                <p>报告中心复用当前页面参数和后端模拟结果。</p>
              </div>
              {boundaryInsightCard}
            </aside>
          </>
        );

      case "audit":
        return (
          <>
            <section className="workbench-main" aria-labelledby="audit-title">
              {renderModuleHeading(
                "audit",
                "任务工作区",
                "审计日志工作台",
                "集中展示资源登记边界、输入充分性、后端状态和本地演示不可用项。"
              )}
              <RegistrationBoundaryPanel boundary={registrationBoundaryDemo} />
              <div className="workbench-panel">
                <div className="panel-head">
                  <h3>{copy.boundaries.title}</h3>
                  <span>本地演示不可用项</span>
                </div>
                <ul className="module-boundary-list">
                  {copy.boundaries.items.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>
              </div>
            </section>
            <aside className="module-insight-panel" aria-label="模块诊断侧栏">
              {backendInsightCard}
              {inputSufficiencyCard}
              <div className="diagnostic-card">
                <span>审计事件</span>
                <strong>演示留痕说明</strong>
                <p>PRD 要求覆盖上传、映射修改、规则配置、计算运行和报告导出；当前只展示本地边界。</p>
              </div>
              {boundaryInsightCard}
            </aside>
          </>
        );
    }
  }

  return (
    <main className="platform-shell">
      <aside className="platform-sidebar" aria-label="平台模块导航">
        <div className="platform-brand">
          <span>Shuyuan / 数元</span>
          <strong>医疗数据数元集成平台</strong>
        </div>
        <nav className="platform-nav">
          {platformModules.map((moduleItem) => (
            <button
              aria-current={activeModule === moduleItem.id ? "page" : undefined}
              className={activeModule === moduleItem.id ? "is-active" : ""}
              key={moduleItem.id}
              onClick={() => setActiveModule(moduleItem.id)}
              type="button"
            >
              {moduleItem.label}
            </button>
          ))}
        </nav>
        <div className="platform-scope">
          <strong>本地联调边界</strong>
          <span>只调用本地 demo API，不连接外部系统，不包含真实患者信息。</span>
        </div>
      </aside>

      <div className="platform-main">
        <header className="platform-topbar">
          <div>
            <h1>{activeModuleItem.title}</h1>
            <p>{activeModuleItem.subtitle}</p>
          </div>
          <div className="topbar-status">
            <span>当前模块：{activeModuleItem.label}</span>
            <strong>后端状态：{backendStatusText}</strong>
          </div>
        </header>

        <section className="workflow-strip" aria-label="可观察任务流">
          {activeModuleItem.workflowSteps.map((step, index) => (
            <div className={index === activeModuleItem.currentStep ? "is-current" : ""} key={step}>
              <span>{index + 1}</span>
              <strong>{step}</strong>
            </div>
          ))}
        </section>

        <section className={`workbench-grid module-view module-${activeModule}`}>
          {renderActiveModule()}
        </section>
      </div>
    </main>
  );
}

export default App;
