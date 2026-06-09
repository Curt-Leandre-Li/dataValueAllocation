import type { ScenarioDefinition } from "../types";

const qualityReadiness = [
  {
    label: "规范性",
    status: "展示型元数据",
    note: "字段命名、格式和结构是否符合约定；不改变数元定价或分配结果。",
  },
  {
    label: "准确性",
    status: "展示型元数据",
    note: "数据内容是否与业务事实保持一致；不作为价格乘数。",
  },
  {
    label: "完整性",
    status: "展示型元数据",
    note: "关键字段和必要记录是否充分；不进入分配输入。",
  },
  {
    label: "唯一性",
    status: "展示型元数据",
    note: "同一对象是否避免重复记录；仅用于治理展示。",
  },
  {
    label: "一致性",
    status: "展示型元数据",
    note: "跨来源、跨时间的数据表达是否一致；不影响金额计算。",
  },
  {
    label: "时效性",
    status: "展示型元数据",
    note: "数据更新频率是否满足使用场景；仅用于准备度说明。",
  },
  {
    label: "可访问性",
    status: "展示型元数据",
    note: "数据是否具备清晰权限和使用路径；不参与收益分配。",
  },
];

export const scenarios: ScenarioDefinition[] = [
  {
    id: "oncology_precision",
    name: "肿瘤精准诊疗",
    subtitle: "围绕诊断、病理、分期、基因与治疗结果的字段计量展示。",
    defaultRecordShuyuanTotal: 76,
    defaultRecordCount: 1200,
    defaultShuyuanUnitPrice: 0.8,
    shuyuanItems: [
      {
        id: "ONC_DEMO",
        label: "患者基础信息",
        description: "年龄、性别、地区、就诊类型",
        shuyuanCost: 1,
      },
      {
        id: "ONC_DIAG",
        label: "诊断信息",
        description: "ICD 编码、肿瘤类型、初诊时间",
        shuyuanCost: 4,
      },
      {
        id: "ONC_PATH",
        label: "病理报告",
        description: "病理类型、分化程度、免疫组化",
        shuyuanCost: 10,
      },
      {
        id: "ONC_STAGE",
        label: "肿瘤分期",
        description: "TNM 分期、临床分期、转移状态",
        shuyuanCost: 8,
      },
      {
        id: "ONC_GENE",
        label: "肿瘤基因突变",
        description: "EGFR、ALK、KRAS、BRAF、MSI、HRD 等",
        shuyuanCost: 25,
      },
      {
        id: "ONC_IMAGE",
        label: "影像报告",
        description: "CT、MRI、PET-CT 结构化影像信息",
        shuyuanCost: 12,
      },
      {
        id: "ONC_TREAT",
        label: "治疗方案",
        description: "手术、放疗、化疗、靶向治疗、免疫治疗",
        shuyuanCost: 8,
      },
      {
        id: "ONC_OUTCOME",
        label: "预后结局",
        description: "复发、转移、生存期、疗效评价",
        shuyuanCost: 8,
      },
    ],
    hospitals: [
      { id: "mock_hospital_a", name: "医院 A", shuyuanContribution: 42000, contractRatio: 0.36 },
      { id: "mock_hospital_b", name: "医院 B", shuyuanContribution: 33000, contractRatio: 0.34 },
      { id: "mock_hospital_c", name: "医院 C", shuyuanContribution: 25000, contractRatio: 0.3 },
    ],
    qualityReadiness,
  },
  {
    id: "diabetes_risk",
    name: "糖尿病慢病管理",
    subtitle: "围绕慢病病史、检验、用药、并发症与随访结果的字段计量展示。",
    defaultRecordShuyuanTotal: 45,
    defaultRecordCount: 1800,
    defaultShuyuanUnitPrice: 0.55,
    shuyuanItems: [
      {
        id: "CHR_DEMO",
        label: "患者基础信息",
        description: "年龄、性别、地区、医保类型",
        shuyuanCost: 1,
      },
      {
        id: "CHR_HISTORY",
        label: "慢病病史",
        description: "病程、既往史、家族史、合并症",
        shuyuanCost: 5,
      },
      {
        id: "CHR_HBA1C",
        label: "糖化血红蛋白与检验",
        description: "HbA1c、空腹血糖、血脂、肾功能",
        shuyuanCost: 8,
      },
      {
        id: "CHR_VITAL",
        label: "体征指标",
        description: "BMI、血压、腰围、心率",
        shuyuanCost: 4,
      },
      {
        id: "CHR_MED",
        label: "用药信息",
        description: "胰岛素、二甲双胍、SGLT2、GLP-1 等",
        shuyuanCost: 6,
      },
      {
        id: "CHR_COMP",
        label: "并发症信息",
        description: "肾病、视网膜病变、神经病变、心血管事件",
        shuyuanCost: 10,
      },
      {
        id: "CHR_FOLLOW",
        label: "随访结局",
        description: "复诊、复查、控制率、再入院",
        shuyuanCost: 8,
      },
      {
        id: "CHR_LIFESTYLE",
        label: "生活方式",
        description: "吸烟、饮酒、运动、饮食",
        shuyuanCost: 3,
      },
    ],
    hospitals: [
      { id: "mock_hospital_a", name: "医院 A", shuyuanContribution: 31000, contractRatio: 0.36 },
      { id: "mock_hospital_b", name: "医院 B", shuyuanContribution: 38000, contractRatio: 0.34 },
      { id: "mock_hospital_c", name: "医院 C", shuyuanContribution: 21000, contractRatio: 0.3 },
    ],
    qualityReadiness,
  },
  {
    id: "infectious_surveillance",
    name: "传染病监测预警",
    subtitle: "围绕区域、人群、检测、测序、接触史与结局的字段计量展示。",
    defaultRecordShuyuanTotal: 70,
    defaultRecordCount: 950,
    defaultShuyuanUnitPrice: 0.72,
    shuyuanItems: [
      {
        id: "INF_DEMO_GEO",
        label: "人群与区域信息",
        description: "年龄段、性别、街道/区县、机构来源",
        shuyuanCost: 2,
      },
      {
        id: "INF_SYMPTOM",
        label: "症状与发病时间",
        description: "发热、咳嗽、腹泻、发病日期",
        shuyuanCost: 6,
      },
      {
        id: "INF_TEST",
        label: "检测结果",
        description: "PCR、抗原、血清学、阳性/阴性、Ct 值",
        shuyuanCost: 10,
      },
      {
        id: "INF_SEQ",
        label: "病原测序",
        description: "病原类型、毒株、变异位点、序列分型",
        shuyuanCost: 20,
      },
      {
        id: "INF_CONTACT",
        label: "接触与暴露史",
        description: "密接、旅行史、聚集场所、院内暴露",
        shuyuanCost: 12,
      },
      {
        id: "INF_VACCINE",
        label: "免疫接种",
        description: "疫苗类型、接种时间、剂次",
        shuyuanCost: 6,
      },
      {
        id: "INF_TIME_GEO",
        label: "时间空间轨迹",
        description: "采样时间、报告时间、机构位置、区域热力",
        shuyuanCost: 8,
      },
      {
        id: "INF_OUTCOME",
        label: "病情结局",
        description: "轻症、重症、住院、死亡、康复",
        shuyuanCost: 6,
      },
    ],
    hospitals: [
      { id: "mock_hospital_a", name: "医院 A", shuyuanContribution: 36000, contractRatio: 0.36 },
      { id: "mock_hospital_b", name: "医院 B", shuyuanContribution: 27000, contractRatio: 0.34 },
      { id: "mock_hospital_c", name: "医院 C", shuyuanContribution: 37000, contractRatio: 0.3 },
    ],
    qualityReadiness,
  },
];
