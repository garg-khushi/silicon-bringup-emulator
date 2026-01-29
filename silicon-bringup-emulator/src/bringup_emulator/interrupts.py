from __future__ import annotations

from dataclasses import dataclass


# Interrupt bit assignments
IRQ_PCIE_AER = 1 << 0
IRQ_ECC = 1 << 1
IRQ_THERMAL = 1 << 2
IRQ_WATCHDOG = 1 << 3


@dataclass
class InterruptController:
    pending: int = 0
    mask: int = 0xFFFFFFFF  # 1=enabled
    handled: int = 0

    def raise_irq(self, irq_bits: int) -> None:
        self.pending |= irq_bits

    def clear_irq(self, irq_bits: int) -> None:
        self.pending &= ~irq_bits

    def get_active(self) -> int:
        return self.pending & self.mask

    def ack_all_active(self) -> int:
        active = self.get_active()
        self.handled |= active
        self.clear_irq(active)
        return active
