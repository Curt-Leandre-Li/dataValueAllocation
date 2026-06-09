import type { ShapleyBusinessDemo } from "../domain/allocation";

export const shapleyContributionDemo: ShapleyBusinessDemo = {
  title: "DAUS 贡献效用评分：从边际贡献到来源方收益分配",
  subtitle:
    "用一个模拟肺癌辅助诊断项目说明：不是简单按数据量分钱，而是看每家医院加入合作后，为整体项目带来的平均新增价值。",
  conclusion:
    "在本模拟案例中，医院 A 的边际贡献最高，医院 B 次之，医院 C 虽然单独贡献较低，但与其他医院组合后仍产生增量价值。因此，DAUS 先形成贡献占比，再作为来源方收益池模拟分配依据。",
  participants: [
    {
      name: "医院 A",
      dataItems: ["基因突变结果", "病理分级", "诊断编码"],
    },
    {
      name: "医院 B",
      dataItems: ["影像结节特征", "病理记录", "随访信息"],
    },
    {
      name: "医院 C",
      dataItems: ["血常规", "基础诊断", "用药记录"],
    },
  ],
  utilityExamples: [
    { name: "无医院参与", utilityValue: 0 },
    { name: "仅医院 A", utilityValue: 18 },
    { name: "仅医院 B", utilityValue: 14 },
    { name: "仅医院 C", utilityValue: 10 },
    { name: "医院 A + 医院 B", utilityValue: 40 },
    { name: "医院 A + 医院 C", utilityValue: 34 },
    { name: "医院 B + 医院 C", utilityValue: 26 },
    { name: "医院 A + 医院 B + 医院 C", utilityValue: 55 },
  ],
  contributionExamples: [
    { name: "医院 A", contributionValue: 24, sharePercent: "43.64%" },
    { name: "医院 B", contributionValue: 18, sharePercent: "32.73%" },
    { name: "医院 C", contributionValue: 13, sharePercent: "23.64%" },
  ],
  sourcePoolAssumption: "假设来源方收益池为 ¥300,000",
  sourcePoolAllocations: [
    { name: "医院 A", sharePercent: "43.64%", allocatedAmount: "¥130,909" },
    { name: "医院 B", sharePercent: "32.73%", allocatedAmount: "¥98,182" },
    { name: "医院 C", sharePercent: "23.64%", allocatedAmount: "¥70,909" },
    { name: "合计", sharePercent: "100%", allocatedAmount: "¥300,000" },
  ],
  distinctionNote:
    "这里展示的是来源方收益池内的模拟分配，不等同于最终合同分成。最终分成仍需结合授权范围、合同约定、合规审查和商务谈判确认。",
  simulationNotice:
    "当前为模拟贡献数据，用于演示 DAUS 在合作博弈下的数据方边际贡献测算逻辑。未来可接入真实模型训练结果、SHAP 值或特征重要性数据进行替换。",
};
