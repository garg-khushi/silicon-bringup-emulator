from __future__ import annotations

from pathlib import Path
from typing import Dict, List

from bringup_emulator.rca import classify_root_causes


def generate_report(out_dir: Path, regs: Dict[str, int]) -> None:
    causes = classify_root_causes(regs)

    lines = []
    lines.append("# Silicon Bring-Up & Validation Report\n")

    lines.append("## Summary\n")
    if not causes:
        lines.append("- No critical reliability issues detected.\n")
    else:
        lines.append(f"- Detected **{len(causes)}** reliability issues.\n")

    lines.append("## Root Cause Analysis\n")
    for i, c in enumerate(causes, 1):
        lines.append(f"### {i}. {c['root_cause']}")
        lines.append(f"- **Confidence:** {int(c['confidence']*100)}%")
        lines.append(f"- **Evidence:** {c['evidence']}")
        lines.append("- **Recommended Next Steps:**")
        for s in c["next_steps"]:
            lines.append(f"  - {s}")
        lines.append("")

    report_path = out_dir / "report.md"
    report_path.write_text("\n".join(lines))
