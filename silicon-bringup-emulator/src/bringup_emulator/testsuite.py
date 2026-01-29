from __future__ import annotations

from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, List

import pandas as pd

from bringup_emulator.platform import Platform
from bringup_emulator.bringup_fsm import BringUpFSM
from bringup_emulator.testplan import TestPlan
from bringup_emulator.events import Event, JsonlLogger


@dataclass
class TestResult:
    test: str
    ok: bool
    details: str


class ValidationRunner:
    def __init__(self, plan: TestPlan, out_dir: Path):
        self.plan = plan
        self.out_dir = out_dir
        self.out_dir.mkdir(parents=True, exist_ok=True)

        self.fail_logger = JsonlLogger(self.out_dir / "failures.jsonl")

        self.platform = Platform(self.plan.platform)
        self.fsm = BringUpFSM(self.platform, self.out_dir, faults=self.plan.faults)

        self._bringup_ran = False

    def _fail(self, test: str, msg: str, **fields: Any) -> None:
        self.fail_logger.log(
            Event.make(
                self.plan.platform.host,
                "validation",
                "TEST",
                "ERROR",
                msg,
                test=test,
                **fields,
            )
        )

    def run(self) -> pd.DataFrame:
        results: List[TestResult] = []

        for tc in self.plan.tests:
            if tc.type == "bringup":
                ok, stage_results = self.fsm.run()
                self._bringup_ran = True
                results.append(TestResult(test=tc.name, ok=ok, details="bringup sequence"))
                if not ok:
                    failed = [r.stage for r in stage_results if not r.ok]
                    self._fail(tc.name, "bringup_failed", failed_stages=failed)

            elif tc.type == "assert_reg":
                if not self._bringup_ran:
                    results.append(TestResult(test=tc.name, ok=False, details="bringup_not_run_yet"))
                    self._fail(tc.name, "bringup_not_run_yet")
                    continue

                addr = int(tc.params["addr"])
                expected = int(tc.params["equals"])
                got = self.platform.regs.read32(addr)
                ok = (got == expected)
                results.append(TestResult(test=tc.name, ok=ok, details=f"reg 0x{addr:X} got={got} expected={expected}"))
                if not ok:
                    self._fail(tc.name, "assert_reg_failed", addr=hex(addr), got=got, expected=expected)
            elif tc.type == "assert_reg_leq":
                if not self._bringup_ran:
                    results.append(TestResult(test=tc.name, ok=False, details="bringup_not_run_yet"))
                    self._fail(tc.name, "bringup_not_run_yet")
                    continue

                addr = int(tc.params["addr"])
                thresh = int(tc.params["leq"])
                got = self.platform.regs.read32(addr)
                ok = (got <= thresh)
                results.append(TestResult(test=tc.name, ok=ok, details=f"reg 0x{addr:X} got={got} <= {thresh}"))
                if not ok:
                    self._fail(tc.name, "assert_reg_leq_failed", addr=hex(addr), got=got, leq=thresh)

            elif tc.type == "assert_state":
                if not self._bringup_ran:
                    results.append(TestResult(test=tc.name, ok=False, details="bringup_not_run_yet"))
                    self._fail(tc.name, "bringup_not_run_yet")
                    continue

                key = str(tc.params["key"])
                expected = tc.params["equals"]
                got = self.platform.state.snapshot().get(key, None)
                ok = (got == expected)
                results.append(TestResult(test=tc.name, ok=ok, details=f"state[{key}] got={got} expected={expected}"))
                if not ok:
                    self._fail(tc.name, "assert_state_failed", key=key, got=got, expected=expected)

            else:
                results.append(TestResult(test=tc.name, ok=False, details=f"unknown test type: {tc.type}"))
                self._fail(tc.name, "unknown_test_type", type=tc.type)

        df = pd.DataFrame([asdict(r) for r in results])
        df.to_csv(self.out_dir / "validation_matrix.csv", index=False)
        return df
