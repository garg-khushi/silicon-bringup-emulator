from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from bringup_emulator import registers as R
from bringup_emulator.events import Event


@dataclass
class Fault:
    name: str
    enabled: bool
    when_stage: str
    params: Dict[str, Any]


def parse_faults(cfg_list: List[Dict[str, Any]]) -> List[Fault]:
    faults: List[Fault] = []
    for d in cfg_list or []:
        name = str(d.get("name"))
        enabled = bool(d.get("enabled", False))
        when_stage = str(d.get("when_stage"))
        params = {k: v for k, v in d.items() if k not in {"name", "enabled", "when_stage"}}
        faults.append(Fault(name=name, enabled=enabled, when_stage=when_stage, params=params))
    return faults


def apply_faults(stage: str, faults: List[Fault], fsm) -> None:
    """
    Mutates platform state + registers, emits logs, raises interrupts if needed.
    """
    for flt in faults:
        if not flt.enabled or flt.when_stage != stage:
            continue

        p = fsm.p  # platform
        # ECC burst
        if flt.name == "ecc_burst":
            add = int(flt.params.get("ecc_ce_add", 0))
            p.state.ecc_ce += add
            p.regs.write32(R.REG_ECC_CE_COUNT, p.state.ecc_ce)
            fsm.logger.log(Event.make(p.cfg.host, "fault", stage, "WARN", "Injected ECC burst", ecc_ce_add=add))

        # PCIe AER storm
        elif flt.name == "pcie_aer_storm":
            add = int(flt.params.get("pcie_aer_add", 0))
            p.state.pcie_aer += add
            p.regs.write32(R.REG_PCIE_AER_COUNT, p.state.pcie_aer)
            fsm.logger.log(Event.make(p.cfg.host, "fault", stage, "WARN", "Injected PCIe AER storm", pcie_aer_add=add))

        # Thermal throttle
        elif flt.name == "thermal_throttle":
            temp = float(flt.params.get("temp_c_set", p.state.temp_c))
            freq = float(flt.params.get("freq_ghz_set", p.state.freq_ghz))
            p.state.temp_c = temp
            p.state.freq_ghz = freq
            p.regs.write32(R.REG_TEMP_C_X10, int(p.state.temp_c * 10))
            p.regs.write32(R.REG_FREQ_MHZ, int(p.state.freq_ghz * 1000))
            fsm.logger.log(Event.make(p.cfg.host, "fault", stage, "WARN", "Injected thermal throttle", temp_c=temp, freq_ghz=freq))

        else:
            fsm.logger.log(Event.make(p.cfg.host, "fault", stage, "WARN", "Unknown fault ignored", fault=flt.name))
