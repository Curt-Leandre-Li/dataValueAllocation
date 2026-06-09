from __future__ import annotations

import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LEGACY_PRODUCT_TERMS = (
    "To" + "ken",
    "to" + "ken",
    "TO" + "KEN",
)
LEGACY_TERM_PATTERN = re.compile(
    "|".join(rf"\b{re.escape(term)}\b" for term in LEGACY_PRODUCT_TERMS)
)

PUBLIC_SCAN_ROOTS = (
    ROOT / "docs",
    ROOT / "demo_ui",
)

EXCLUDED_DIR_NAMES = {
    ".git",
    ".pytest_cache",
    ".vercel",
    "__pycache__",
    "build",
    "coverage",
    "dist",
    "node_modules",
    "source_materials",
}

EXCLUDED_FILE_NAMES = {
    "AGENTS.md",
    "codex_refactor_plan.md",
    "package-lock.json",
    "shuyuan_prd_v1.md",
    "shuyuan_project_flow.md",
}

EXCLUDED_SUFFIXES = {
    ".lock",
}


def iter_public_text_files() -> list[Path]:
    files: list[Path] = []
    for root in PUBLIC_SCAN_ROOTS:
        if not root.exists():
            continue
        for path in root.rglob("*"):
            if not path.is_file():
                continue
            relative_parts = path.relative_to(ROOT).parts
            if any(part in EXCLUDED_DIR_NAMES for part in relative_parts):
                continue
            if path.name in EXCLUDED_FILE_NAMES:
                continue
            if path.suffix in EXCLUDED_SUFFIXES:
                continue
            files.append(path)
    return sorted(files)


def test_public_docs_and_demo_ui_do_not_expose_legacy_product_terms() -> None:
    failures: list[str] = []

    for path in iter_public_text_files():
        text = path.read_text(encoding="utf-8")
        for line_number, line in enumerate(text.splitlines(), start=1):
            if LEGACY_TERM_PATTERN.search(line):
                relative_path = path.relative_to(ROOT)
                failures.append(f"{relative_path}:{line_number}: {line.strip()}")

    assert not failures, "Legacy product terms found:\n" + "\n".join(
        failures
    )
