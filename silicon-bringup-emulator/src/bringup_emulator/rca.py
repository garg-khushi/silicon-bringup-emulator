from __future__ import annotations

from typing import Dict, List


def classify_root_causes(regs: Dict[str, int]) -> List[Dict]:
    """
    Expert-rule based RCA for silicon bring-up failures.
    """
    causes = []

    ecc = regs.get("0x0200", 0)
    aer = regs.get("0x0300", 0)
    temp = regs.get("0x0400", 0) / 10.0

    if ecc > 10:
        causes.append({
            "root_cause": "DRAM / ECC reliability issue",
            "confidence": 0.85,
            "evidence": f"ECC CE count = {ecc}",
            "next_steps": [
                "Run memory stress with ECC logging enabled",
                "Check memory timing margins",
                "Inspect DRAM training parameters",
            ],
        })

    if aer > 20:
        causes.append({
            "root_cause": "PCIe link instability",
            "confidence": 0.90,
            "evidence": f"PCIe AER count = {aer}",
            "next_steps": [
                "Enable PCIe link retrain logs",
                "Check signal integrity / equalization",
                "Run PCIe stress under reduced link speed",
            ],
        })

    if temp > 85:
        causes.append({
            "root_cause": "Thermal throttling / power issue",
            "confidence": 0.80,
            "evidence": f"Temperature reached {temp:.1f}C",
            "next_steps": [
                "Verify thermal sensors and limits",
                "Run workload with power capping",
                "Inspect cooling and airflow",
            ],
        })

    return causes
