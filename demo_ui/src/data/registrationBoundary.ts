import type { RegistrationBoundaryDemo } from "../domain/prd";

export const registrationBoundaryDemo: RegistrationBoundaryDemo = {
  title: "资源与合规登记边界",
  summary:
    "PRD 要求登记字段目录、数据字典、授权范围和脱敏状态。当前本地演示不执行登记，只展示这些步骤在正式流程中的位置。",
  items: [
    {
      title: "字段目录上传",
      prdRequirement: "登记可参与计量的字段清单、字段含义和字段归属。",
      demoStatus: "未执行",
      localDemoHandling: "页面使用静态模拟字段，不解析上传文件。",
    },
    {
      title: "数据字典上传",
      prdRequirement: "登记字段类型、枚举、长度、精度和标准映射关系。",
      demoStatus: "未执行",
      localDemoHandling: "页面只展示模拟映射结果，不生成真实数据字典。",
    },
    {
      title: "授权范围登记",
      prdRequirement: "记录数据可使用场景、授权边界和参与方确认信息。",
      demoStatus: "未执行",
      localDemoHandling: "页面只说明授权边界，不做线上审批或法律认证。",
    },
    {
      title: "脱敏状态登记",
      prdRequirement: "记录脱敏口径、处理状态和审计留痕。",
      demoStatus: "未执行",
      localDemoHandling: "页面不处理原始数据，不声称完成真实脱敏。",
    },
  ],
  notes: [
    "当前本地演示不执行登记、审批或生产系统对接。",
    "不是法律认证，也不代表监管批准或最终合同分成。",
    "正式项目仍需结合授权范围、合规审查、合同约定和人工确认。",
  ],
};
