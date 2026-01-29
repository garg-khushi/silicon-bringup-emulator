from __future__ import annotations

from dataclasses import dataclass
from typing import Dict


# Simple MMIO register addresses (toy but realistic pattern)
REG_BOOT_STAGE = 0x0000
REG_BOOT_STATUS = 0x0004  # bit0=PASS, bit1=FAIL
REG_ERROR_CODE = 0x0008

REG_PCIE_DEV_COUNT = 0x0100
REG_ECC_CE_COUNT = 0x0200
REG_PCIE_AER_COUNT = 0x0300

REG_TEMP_C_X10 = 0x0400  # temp*10
REG_FREQ_MHZ = 0x0404


@dataclass
class RegisterFile:
    regs: Dict[int, int]

    def __init__(self):
        self.regs = {}

    def read32(self, addr: int) -> int:
        return int(self.regs.get(addr, 0)) & 0xFFFFFFFF

    def write32(self, addr: int, value: int) -> None:
        self.regs[addr] = int(value) & 0xFFFFFFFF

    def dump(self) -> Dict[str, int]:
        # return sorted address->value mapping
        return {f"0x{a:04X}": self.read32(a) for a in sorted(self.regs.keys())}
