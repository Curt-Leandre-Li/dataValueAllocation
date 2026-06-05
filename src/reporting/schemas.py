from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class AllocationArtifactPaths:
    metrics_json: Path
    run_summary_json: Path
    source_level_allocation_csv: Path
    demo_summary_report_md: Path
