from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Any
from bringup_emulator.registers import RegisterFile
from bringup_emulator.interrupts import InterruptController


@dataclass
class PlatformConfig:
    host: str = "host_00"
    has_pcie: bool = True
    has_dram: bool = True
    dram_type: str = "DDR5"
    pcie_devices: int = 2  # e.g., NIC + accelerator
    firmware_version: str = "fw_0.1.0"


@dataclass
class PlatformState:
    # High-level state flags
    reset_done: bool = False
    rom_done: bool = False
    fw_loaded: bool = False
    init_done: bool = False
    enumerated: bool = False
    mem_trained: bool = False
    ready: bool = False

    # Diagnostics / counters
    pcie_enumerated_devices: int = 0
    ecc_ce: int = 0
    pcie_aer: int = 0
    temp_c: float = 60.0
    freq_ghz: float = 2.8

    def snapshot(self) -> Dict[str, Any]:
        return {
            "reset_done": self.reset_done,
            "rom_done": self.rom_done,
            "fw_loaded": self.fw_loaded,
            "init_done": self.init_done,
            "enumerated": self.enumerated,
            "mem_trained": self.mem_trained,
            "ready": self.ready,
            "pcie_enumerated_devices": self.pcie_enumerated_devices,
            "ecc_ce": self.ecc_ce,
            "pcie_aer": self.pcie_aer,
            "temp_c": self.temp_c,
            "freq_ghz": self.freq_ghz,
        }


class Platform:
    def __init__(self, cfg: PlatformConfig):
        self.cfg = cfg
        self.state = PlatformState()
        self.regs = RegisterFile()
        self.irq = InterruptController()
