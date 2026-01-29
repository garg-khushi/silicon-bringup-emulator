from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple

from bringup_emulator.events import Event, JsonlLogger
from bringup_emulator.platform import Platform
from bringup_emulator import registers as R
from bringup_emulator.diag import write_json
from bringup_emulator.faults import apply_faults


STAGES = [
    "RESET",
    "ROM",
    "FW_LOAD",
    "INIT",
    "ENUM",
    "MEM_TRAIN",
    "READY",
]


@dataclass
class StageResult:
    stage: str
    ok: bool
    duration_ms: int


class BringUpFSM:
    def __init__(self, platform: Platform, out_dir: Path, faults=None):

        self.p = platform
        self.out_dir = out_dir
        self.out_dir.mkdir(parents=True, exist_ok=True)
        self.logger = JsonlLogger(self.out_dir / "bringup_logs.jsonl")
        self.timeline: List[Dict] = []
        self.faults = faults

    def _run_stage(self, stage: str, fn) -> StageResult:
        t0 = time.time()

        ok = True  # ✅ define early so it always exists

        self.logger.log(
            Event.make(self.p.cfg.host, "bringup", stage, "INFO", f"stage_start:{stage}")
        )

        try:
            # fault injection happens before stage execution
            apply_faults(stage, self.faults, self)
            fn()
        except Exception as e:
            ok = False
            self.logger.log(
                Event.make(
                    self.p.cfg.host,
                    "bringup",
                    stage,
                    "ERROR",
                    f"stage_error:{stage}",
                    error=str(e),
                )
            )

        dt_ms = int((time.time() - t0) * 1000)

        self.logger.log(
            Event.make(
                self.p.cfg.host,
                "bringup",
                stage,
                "INFO",
                f"stage_end:{stage}",
                ok=ok,
                ms=dt_ms,
            )
        )

        self.timeline.append(
            {
                "stage": stage,
                "ok": ok,
                "duration_ms": dt_ms,
                "state": self.p.state.snapshot(),
            }
        )

        return StageResult(stage=stage, ok=ok, duration_ms=dt_ms)

    def reset(self) -> None:
        time.sleep(0.05)
        self.p.state.reset_done = True

    def rom(self) -> None:
        if not self.p.state.reset_done:
            raise RuntimeError("ROM requires reset_done")
        time.sleep(0.05)
        self.p.state.rom_done = True

    def fw_load(self) -> None:
        if not self.p.state.rom_done:
            raise RuntimeError("FW_LOAD requires rom_done")
        time.sleep(0.08)
        self.p.state.fw_loaded = True

    def init(self) -> None:
        if not self.p.state.fw_loaded:
            raise RuntimeError("INIT requires fw_loaded")
        time.sleep(0.07)
        self.p.state.init_done = True

    def enum(self) -> None:
        if not self.p.state.init_done:
            raise RuntimeError("ENUM requires init_done")

        if not self.p.cfg.has_pcie:
            self.p.state.enumerated = True
            self.p.state.pcie_enumerated_devices = 0
            self.p.regs.write32(R.REG_PCIE_DEV_COUNT, 0)
            return

        time.sleep(0.06)
        self.p.state.pcie_enumerated_devices = self.p.cfg.pcie_devices
        self.p.state.enumerated = True

        # ✅ always write enumeration result
        self.p.regs.write32(R.REG_PCIE_DEV_COUNT, self.p.state.pcie_enumerated_devices)


    def mem_train(self) -> None:
        if not self.p.state.enumerated:
            raise RuntimeError("MEM_TRAIN requires enumerated")

        if not self.p.cfg.has_dram:
            self.p.state.mem_trained = True
            return

        time.sleep(0.09)
        self.p.state.mem_trained = True

        self.p.regs.write32(R.REG_TEMP_C_X10, int(self.p.state.temp_c * 10))
        self.p.regs.write32(R.REG_FREQ_MHZ, int(self.p.state.freq_ghz * 1000))


    def ready(self) -> None:
        if not self.p.state.mem_trained:
            raise RuntimeError("READY requires mem_trained")
        self.p.state.ready = True

    def run(self) -> Tuple[bool, List[StageResult]]:
        results: List[StageResult] = []
        stage_map = {
            "RESET": self.reset,
            "ROM": self.rom,
            "FW_LOAD": self.fw_load,
            "INIT": self.init,
            "ENUM": self.enum,
            "MEM_TRAIN": self.mem_train,
            "READY": self.ready,
        }

        overall_ok = True
        for st in STAGES:
            r = self._run_stage(st, stage_map[st])
            results.append(r)
            if not r.ok:
                overall_ok = False
                break

        # write timeline
        import json
        tl_path = self.out_dir / "bringup_timeline.json"
        tl_path.write_text(json.dumps(self.timeline, indent=2))

        # dump MMIO registers + interrupt state (bring-up artifacts)
        write_json(self.out_dir / "regs_dump.json", self.p.regs.dump())
        write_json(
            self.out_dir / "irq_state.json",
            {"pending": self.p.irq.pending, "mask": self.p.irq.mask, "handled": self.p.irq.handled},
        )

        return overall_ok, results

