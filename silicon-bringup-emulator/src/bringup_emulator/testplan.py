from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List

import yaml

from bringup_emulator.platform import PlatformConfig
from bringup_emulator.faults import Fault, parse_faults


@dataclass
class TestCase:
    name: str
    type: str
    params: Dict[str, Any]


@dataclass
class TestPlan:
    seed: int
    platform: PlatformConfig
    faults: List[Fault]
    tests: List[TestCase]


def load_testplan(path: Path) -> TestPlan:
    data = yaml.safe_load(path.read_text())

    seed = int(data.get("seed", 42))

    p = data.get("platform", {}) or {}
    pcfg = PlatformConfig(
        host=str(p.get("host", "host_00")),
        has_pcie=bool(p.get("has_pcie", True)),
        has_dram=bool(p.get("has_dram", True)),
        dram_type=str(p.get("dram_type", "DDR5")),
        pcie_devices=int(p.get("pcie_devices", 2)),
        firmware_version=str(p.get("firmware_version", "fw_0.1.0")),
    )

    faults = parse_faults(data.get("faults", []) or [])

    tests: List[TestCase] = []
    for t in data.get("tests", []) or []:
        tests.append(
            TestCase(
                name=str(t.get("name")),
                type=str(t.get("type")),
                params={k: v for k, v in t.items() if k not in {"name", "type"}},
            )
        )

    return TestPlan(seed=seed, platform=pcfg, faults=faults, tests=tests)
