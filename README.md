# Silicon Bring-Up & Validation Emulator

## Overview

This project is a **post-silicon bring-up and validation framework** that emulates how data-center ASICs are initialized, validated, and debugged after fabrication.

It models the **full silicon bring-up lifecycle** — from reset and firmware load to PCIe enumeration and DRAM training — and applies **validation testplans, fault injection, quality gates, and automated root-cause analysis**.

The system mirrors real-world scenarios where silicon **boots successfully but fails reliability thresholds** under stress, enabling faster triage and actionable debug guidance.

---

## Problem Statement

In production data centers, silicon failures often manifest as **intermittent or workload-triggered issues** rather than deterministic boot failures.  
Examples include:

- DRAM ECC correctable error bursts  
- PCIe AER storms and link instability  
- Thermal throttling causing performance regressions  

Traditional bring-up tools confirm boot success but do not automatically **correlate failures, localize subsystems, or recommend next debug steps**.

### Goal

Build a software framework that:

- Emulates ASIC bring-up sequencing
- Applies declarative validation testplans
- Injects realistic silicon faults
- Detects reliability failures
- Automatically classifies root causes
- Generates actionable debug and remediation reports

---

## What This Project Demonstrates

- **Post-silicon bring-up sequencing** (RESET → READY)
- **Validation-driven silicon reliability testing**
- **Fault injection** for DRAM, PCIe, and thermal subsystems
- **Ordered quality-gate enforcement**
- **Automated root-cause analysis with confidence**
- **Actionable "next steps" for debug and mitigation**
- **Data-center silicon lifecycle thinking**

---

## Architecture

```
Testplan (YAML)
      │
      ▼
Bring-Up FSM ──▶ MMIO Registers ──▶ Validation Runner
      │                                     │
      ▼                                     ▼
Fault Injection                       Quality Gates
      │                                     │
      └────────────▶ Failure Logs ◀─────────┘
                          │
                          ▼
                 Root Cause Analysis
                          │
                          ▼
                      report.md
```

---

## Bring-Up Flow

The bring-up finite state machine models a real ASIC boot sequence:

1. **RESET** – Hardware reset and state clear  
2. **ROM** – Boot ROM execution  
3. **FW_LOAD** – Firmware load and verification  
4. **INIT** – Platform initialization  
5. **ENUM** – PCIe device enumeration  
6. **MEM_TRAIN** – DRAM training and calibration  
7. **READY** – Platform ready for workloads  

Each stage updates registers, emits logs, and enforces ordering constraints.

---

## Fault Injection (Failure Modeling)

The emulator supports **controlled fault injection** during bring-up stages:

| Fault Type | Injected During | Modeled Effect |
|----------|---------------|---------------|
| ECC burst | MEM_TRAIN | ECC CE counter spike |
| PCIe AER storm | ENUM | PCIe AER counter spike |
| Thermal throttling | MEM_TRAIN | High temperature + freq drop |

These faults simulate **real post-silicon reliability issues** rather than simple boot failures.

---

## Validation Framework

Validation is **testplan-driven** using YAML:

- Bring-up execution
- Register assertions
- State assertions
- Quality gates (threshold checks)

### Example Validation Checks

- Boot reaches READY
- PCIe device count matches expected
- DRAM training completed
- ECC CE count below threshold
- PCIe AER below threshold
- Temperature below limit

Validation results are written to:
- `validation_matrix.csv`
- `failures.jsonl`

---

## Root Cause Analysis Engine

When validation fails, the system:

1. Analyzes MMIO registers
2. Applies expert-rule classification
3. Ranks root causes with confidence
4. Generates actionable debug steps

### Example Root Causes

- **DRAM / ECC reliability issue**
- **PCIe link instability**
- **Thermal throttling / power issue**

Each includes:
- Confidence score
- Evidence
- Recommended next debug actions

---

## Output Artifacts

Each run produces:

- `bringup_logs.jsonl` – structured bring-up logs
- `regs_dump.json` – MMIO register snapshot
- `validation_matrix.csv` – validation results
- `failures.jsonl` – structured failure events
- `report.md` – root-cause analysis & next steps

---

## One-Command Demo

### Good silicon
```bash
bringup validate --plan data/demo/testplan.yaml --out out
```

### Faulty silicon
```bash
bringup validate --plan data/demo/testplan_bad.yaml --out out_bad
```

### Example Output (Faulty Silicon)
```
- Detected 3 reliability issues:
  - DRAM / ECC reliability issue (85%)
  - PCIe link instability (90%)
  - Thermal throttling (80%)
```

Automatically generated `report.md` includes:
- Root causes
- Evidence
- Debug & remediation steps

---

## Why This Matters

This project mirrors real infra silicon enablement workflows, where:
- Chips boot successfully
- Reliability issues surface under stress
- Validation gates catch failures
- Engineers need fast, explainable triage

The framework demonstrates silicon lifecycle thinking, not just software correctness.

---

## Skills & Concepts Demonstrated

- ASIC bring-up & post-silicon validation
- MMIO register modeling
- PCIe, DRAM, and thermal subsystem reasoning
- Fault injection and failure reproduction
- Validation pipelines and quality gates
- Debug automation and root-cause analysis
