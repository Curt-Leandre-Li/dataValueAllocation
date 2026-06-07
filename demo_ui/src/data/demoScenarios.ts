import type { ScenarioHeatmapItem } from "../domain/shuyuan";

export const heatmapSelectedShuyuanName = "肿瘤基因突变数元";

export const scenarioHeatmapItems: ScenarioHeatmapItem[] = [
  {
    scenarioId: "oncology_precision",
    scenarioName: "肿瘤精准诊疗",
    invocationCount: 1280,
    shuyuanConsumptionMultiplier: 2.4,
    demandIntensity: "高需求",
  },
  {
    scenarioId: "real_world_treatment",
    scenarioName: "真实世界疗效观察",
    invocationCount: 960,
    shuyuanConsumptionMultiplier: 2.1,
    demandIntensity: "高需求",
  },
  {
    scenarioId: "clinical_trial_matching",
    scenarioName: "临床研究入组筛选",
    invocationCount: 720,
    shuyuanConsumptionMultiplier: 1.8,
    demandIntensity: "稳定需求",
  },
  {
    scenarioId: "genetic_counseling",
    scenarioName: "遗传咨询与随访",
    invocationCount: 410,
    shuyuanConsumptionMultiplier: 1.35,
    demandIntensity: "稳定需求",
  },
  {
    scenarioId: "long_tail_registry",
    scenarioName: "罕见肿瘤登记分析",
    invocationCount: 180,
    shuyuanConsumptionMultiplier: 1.15,
    demandIntensity: "长尾需求",
  },
];
