from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEMO_UI_DIR = ROOT / "demo_ui"
SRC_DIR = DEMO_UI_DIR / "src"
EXPECTED_SCENARIO_NAMES = {
    "肿瘤精准诊疗",
    "糖尿病慢病管理",
    "传染病监测预警",
}
REQUIRED_DEMO_NOTICE = (
    "本地演示：页面使用本地 demo API 返回的分配模拟结果，不连接外部系统，不包含真实患者信息。"
)
EXPECTED_SHUYUAN_IDS = {
    "ONC_DEMO",
    "ONC_DIAG",
    "ONC_PATH",
    "ONC_STAGE",
    "ONC_GENE",
    "ONC_IMAGE",
    "ONC_TREAT",
    "ONC_OUTCOME",
    "CHR_DEMO",
    "CHR_HISTORY",
    "CHR_HBA1C",
    "CHR_VITAL",
    "CHR_MED",
    "CHR_COMP",
    "CHR_FOLLOW",
    "CHR_LIFESTYLE",
    "INF_DEMO_GEO",
    "INF_SYMPTOM",
    "INF_TEST",
    "INF_SEQ",
    "INF_CONTACT",
    "INF_VACCINE",
    "INF_TIME_GEO",
    "INF_OUTCOME",
}
REQUIRED_PHASE6_COMPONENTS = {
    "ShuyuanExplainer.tsx",
    "FactorWeightLibrary.tsx",
    "ScenarioHeatmap.tsx",
    "SimulationComparison.tsx",
    "ShuyuanSelector.tsx",
}
REQUIRED_C3F_COMPONENTS = {
    "ExpertConfigurationPanel.tsx",
    "RegistrationBoundaryPanel.tsx",
}
REQUIRED_PHASE6_DATA_FILES = {
    "api/allocationSimulation.ts",
    "domain/shuyuan.ts",
    "domain/allocation.ts",
    "domain/quality.ts",
    "domain/prd.ts",
    "data/shuyuanFactors.ts",
    "data/demoScenarios.ts",
    "data/allocationSchemes.ts",
    "data/expertConfiguration.ts",
    "data/registrationBoundary.ts",
}
REQUIRED_PHASE6_COPY = {
    "数元说文解字",
    "高质量医疗数元因子权重库",
    "数元场景热度图谱",
    "多方案收益分配对比",
    "数元名称",
    "所属场景",
    "构成：场景与因子",
    "拼音与声调：因子属性与分类",
    "偏旁部首：关联因子",
    "可组成词语：实际应用",
    "基础数元",
    "场景系数",
    "质量调整因子",
    "最终数元消耗",
    "assumptions",
    "demo source",
    "数元消耗倍率",
    "加权贡献分方案",
    "合同比例方案",
    "Shapley 模拟方案",
    "not_applicable",
}
REQUIRED_C3F_COPY = {
    "专家配置台",
    "基础数元映射",
    "场景系数矩阵",
    "质量因子分档",
    "专家估算",
    "模拟样例",
    "60–70 分档为演示假设，待产品确认",
    "资源与合规登记边界",
    "字段目录上传",
    "数据字典上传",
    "授权范围登记",
    "脱敏状态登记",
    "当前本地演示不执行登记",
    "不是法律认证",
    "不代表最终合同分成",
}
REQUIRED_PLATFORM_WORKBENCH_COPY = {
    "项目总览",
    "数元计量",
    "质量评估",
    "分配模拟",
    "报告中心",
    "审计日志",
    "任务工作区",
    "诊断侧栏",
    "当前任务",
    "后端状态",
    "输入充分性",
    "下一步动作",
    "准备输入",
    "运行模拟",
    "查看结果",
    "处理不足",
    "导出材料",
}
REQUIRED_PLATFORM_MODULE_IDS = {
    "overview",
    "shuyuan",
    "quality",
    "allocation",
    "reports",
    "audit",
}
REQUIRED_MODULE_VIEW_COPY = {
    "平台总览",
    "数元计量工作台",
    "质量评估工作台",
    "分配模拟工作台",
    "报告中心工作台",
    "审计日志工作台",
}
MOCK_HOSPITAL_IDS = {
    "mock_hospital_a",
    "mock_hospital_b",
    "mock_hospital_c",
}
FORBIDDEN_REAL_DATA_CLAIMS = {
    "patient name",
    "medical record number",
    "真实患者姓名",
    "真实病历号",
    "使用真实医院数据",
    "使用真实患者数据",
    "包含真实医院数据",
    "包含真实患者数据",
    "最终合同分成已确认",
    "法律认证通过",
    "监管批准通过",
    "已获监管批准",
}
FORBIDDEN_PRODUCTION_SURFACES = {
    "生产接口",
    "后端上传解析",
    "数据库写入",
    "用户认证",
    "持久化保存",
    "自动会计入账",
    "资产证券化",
    "区块链发行",
    "代币发行",
}


def read_ui_source_texts() -> dict[Path, str]:
    return {
        path: path.read_text(encoding="utf-8")
        for path in [DEMO_UI_DIR / "index.html", *SRC_DIR.rglob("*")]
        if path.is_file() and not path.name.endswith(".test.ts")
    }


def read_visible_ui_texts() -> dict[Path, str]:
    visible_roots = [
        SRC_DIR / "App.tsx",
        SRC_DIR / "components",
        SRC_DIR / "config",
        DEMO_UI_DIR / "index.html",
    ]
    paths: list[Path] = []
    for root in visible_roots:
        if root.is_file():
            paths.append(root)
        elif root.exists():
            paths.extend(path for path in root.rglob("*") if path.is_file())
    return {path: path.read_text(encoding="utf-8") for path in sorted(paths)}


def test_demo_ui_react_typescript_files_exist() -> None:
    assert (DEMO_UI_DIR / "index.html").is_file()
    assert (DEMO_UI_DIR / "package.json").is_file()
    assert (DEMO_UI_DIR / "tsconfig.json").is_file()
    assert (DEMO_UI_DIR / "vite.config.ts").is_file()
    assert (SRC_DIR / "main.tsx").is_file()
    assert (SRC_DIR / "App.tsx").is_file()
    assert (SRC_DIR / "config" / "scenarios.ts").is_file()
    assert (SRC_DIR / "utils" / "calculations.ts").is_file()
    assert (SRC_DIR / "utils" / "calculations.test.ts").is_file()


def test_demo_ui_phase6_modules_and_domain_files_exist() -> None:
    component_names = {
        path.name for path in (SRC_DIR / "components").glob("*.tsx")
    }
    data_domain_paths = {
        path.relative_to(SRC_DIR).as_posix()
        for path in [
            *(SRC_DIR / "api").glob("*.ts"),
            *(SRC_DIR / "data").glob("*.ts"),
            *(SRC_DIR / "domain").glob("*.ts"),
        ]
    }

    assert REQUIRED_PHASE6_COMPONENTS.issubset(component_names)
    assert REQUIRED_C3F_COMPONENTS.issubset(component_names)
    assert REQUIRED_PHASE6_DATA_FILES.issubset(data_domain_paths)
    assert not (SRC_DIR / "components" / "TokenSelector.tsx").exists()


def test_demo_ui_has_lan_startup_script() -> None:
    package_json = json.loads((DEMO_UI_DIR / "package.json").read_text())

    assert package_json["scripts"]["dev:lan"] == (
        "vite --host 0.0.0.0 --port 3000"
    )


def test_demo_ui_scenarios_and_tokens_are_single_configured_source() -> None:
    scenario_source = (SRC_DIR / "config" / "scenarios.ts").read_text(
        encoding="utf-8"
    )

    assert {name for name in EXPECTED_SCENARIO_NAMES if name in scenario_source} == (
        EXPECTED_SCENARIO_NAMES
    )
    assert {item_id for item_id in EXPECTED_SHUYUAN_IDS if item_id in scenario_source} == (
        EXPECTED_SHUYUAN_IDS
    )
    assert scenario_source.count("shuyuanItems: [") == 3
    assert scenario_source.count("defaultRecordShuyuanTotal") == 3


def test_demo_ui_displays_mock_data_notice() -> None:
    combined_text = "\n".join(read_ui_source_texts().values())

    assert REQUIRED_DEMO_NOTICE in combined_text


def test_demo_ui_phase6_required_copy_is_present() -> None:
    combined_text = "\n".join(read_ui_source_texts().values())

    for phrase in REQUIRED_PHASE6_COPY:
        assert phrase in combined_text


def test_demo_ui_c3f_prd_copy_is_present() -> None:
    combined_text = "\n".join(read_ui_source_texts().values())

    for phrase in REQUIRED_C3F_COPY:
        assert phrase in combined_text


def test_demo_ui_uses_platform_workbench_shell_from_ui_concept() -> None:
    combined_text = "\n".join(read_visible_ui_texts().values())
    app_source = (SRC_DIR / "App.tsx").read_text(encoding="utf-8")

    for phrase in REQUIRED_PLATFORM_WORKBENCH_COPY:
        assert phrase in combined_text

    assert "platform-shell" in app_source
    assert "platform-sidebar" in app_source
    assert "workbench-main" in app_source
    assert "module-insight-panel" in app_source
    assert "platform-hero" not in app_source


def test_demo_ui_left_navigation_drives_module_views() -> None:
    combined_text = "\n".join(read_visible_ui_texts().values())
    app_source = (SRC_DIR / "App.tsx").read_text(encoding="utf-8")

    for module_id in REQUIRED_PLATFORM_MODULE_IDS:
        assert f'id: "{module_id}"' in app_source
        assert f'case "{module_id}"' in app_source

    for phrase in REQUIRED_MODULE_VIEW_COPY:
        assert phrase in combined_text

    assert 'useState<PlatformModuleId>("overview")' in app_source
    assert "setActiveModule(moduleItem.id)" in app_source
    assert "activeModule === moduleItem.id" in app_source
    assert "diagnostic-sidebar" not in app_source
    assert "details-grid" not in app_source


def test_demo_ui_marks_demo_sources_and_expert_assumptions() -> None:
    data_text = "\n".join(
        path.read_text(encoding="utf-8")
        for path in (SRC_DIR / "data").glob("*.ts")
    )
    ui_text = "\n".join(read_ui_source_texts().values())

    assert "isDemoData: true" in data_text
    assert 'evidenceLevel: "demo_expert_assumption"' in data_text
    assert 'sourceType: "demo_fixture"' in data_text
    assert "演示数据" in ui_text
    assert "专家假设 + 模拟样例数据" in ui_text


def test_demo_ui_technical_labels_are_confined_to_technical_notes() -> None:
    combined_text = "\n".join(read_visible_ui_texts().values())

    assert "技术备注" in combined_text
    assert "evidence_level" not in combined_text
    assert "source_type" not in combined_text
    assert "WeightedContributionAllocator" not in combined_text
    assert "ContractRatioAllocator" not in combined_text
    assert "ShapleySimulationAllocator" not in combined_text
    assert "demo_fixture" not in combined_text


def test_demo_ui_heatmap_uses_shuyuan_consumption_multiplier() -> None:
    combined_text = "\n".join(read_ui_source_texts().values())
    legacy_heatmap_phrase = "To" + "ken 消耗倍率"

    assert "数元消耗倍率" in combined_text
    assert legacy_heatmap_phrase not in combined_text


def test_demo_ui_shows_shapley_not_applicable_honestly() -> None:
    combined_text = "\n".join(read_ui_source_texts().values())

    assert "Shapley 模拟方案" in combined_text
    assert "not_applicable" in combined_text
    assert "缺少字段级边际贡献输入" in combined_text


def test_demo_ui_sample_sources_are_generic() -> None:
    all_demo_text = "\n".join(read_ui_source_texts().values()).lower()
    assert MOCK_HOSPITAL_IDS.issubset(set(re.findall(r"mock_hospital_[abc]", all_demo_text)))
    assert not any(marker in all_demo_text for marker in FORBIDDEN_REAL_DATA_CLAIMS)


def test_demo_ui_does_not_include_quality_allocation_fields() -> None:
    combined_text = "\n".join(read_ui_source_texts().values()).lower()

    assert "quality_weight" not in combined_text
    assert "quality_score" not in combined_text


def test_demo_ui_does_not_reimplement_shapley_logic() -> None:
    combined_text = "\n".join(read_ui_source_texts().values()).lower()

    assert "coalition" not in combined_text
    assert "factorial" not in combined_text
    assert "permutation" not in combined_text
    assert "marginal" not in combined_text


def test_demo_ui_has_no_runtime_external_network_dependency() -> None:
    source_text = "\n".join(read_ui_source_texts().values()).lower()

    assert "cdn" not in source_text
    assert not re.search(r"https?://", source_text)
    assert not re.search(r"fetch\([\"']https?://", source_text)
    assert "openai" not in source_text
    assert "requests" not in source_text
    assert "httpx" not in source_text


def test_demo_ui_only_calls_local_demo_api_route() -> None:
    api_source = (SRC_DIR / "api" / "allocationSimulation.ts").read_text(
        encoding="utf-8"
    )
    source_text = "\n".join(read_ui_source_texts().values())

    assert '"/api/allocation/simulate"' in api_source
    assert "fetch(LOCAL_ALLOCATION_SIMULATION_ENDPOINT" in api_source
    assert not re.search(r"fetch\([\"']https?://", source_text)
    assert "static fallback" not in source_text.lower()


def test_demo_ui_does_not_bundle_secret_or_environment_references() -> None:
    source_text = "\n".join(read_ui_source_texts().values()).lower()

    assert "import.meta.env" not in source_text
    assert "process.env" not in source_text
    assert "api_key" not in source_text
    assert "apikey" not in source_text
    assert "secret" not in source_text


def test_demo_ui_does_not_introduce_forbidden_backend_surfaces() -> None:
    package_json = json.loads((DEMO_UI_DIR / "package.json").read_text())
    app_source = "\n".join(
        text
        for path, text in read_ui_source_texts().items()
        if path.suffix in {".ts", ".tsx"}
    ).lower()

    assert "localstorage" not in app_source
    assert "indexeddb" not in app_source
    assert "mar_adjustment" not in app_source
    assert "bert" not in app_source
    assert "llm" not in app_source
    assert not any(marker.lower() in app_source for marker in FORBIDDEN_PRODUCTION_SURFACES)
    assert set(package_json["dependencies"]) == {
        "react",
        "react-dom",
    }
    assert set(package_json["devDependencies"]) == {
        "@vitejs/plugin-react",
        "@types/react",
        "@types/react-dom",
        "jsdom",
        "typescript",
        "vite",
        "vitest",
    }


def test_demo_ui_ignored_artifacts_are_not_required_source_contracts() -> None:
    local_ignore = (DEMO_UI_DIR / ".gitignore").read_text(encoding="utf-8")
    readme_text = (DEMO_UI_DIR / "README.md").read_text(encoding="utf-8")

    for ignored_path in ("node_modules/", "dist/", ".vercel/", "*.tsbuildinfo", "sample_artifacts/"):
        assert ignored_path in local_ignore
    assert "The demo source does not require `sample_artifacts/` for tests." in readme_text
