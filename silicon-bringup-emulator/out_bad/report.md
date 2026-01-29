# Silicon Bring-Up & Validation Report

## Summary

- Detected **3** reliability issues.

## Root Cause Analysis

### 1. DRAM / ECC reliability issue
- **Confidence:** 85%
- **Evidence:** ECC CE count = 120
- **Recommended Next Steps:**
  - Run memory stress with ECC logging enabled
  - Check memory timing margins
  - Inspect DRAM training parameters

### 2. PCIe link instability
- **Confidence:** 90%
- **Evidence:** PCIe AER count = 300
- **Recommended Next Steps:**
  - Enable PCIe link retrain logs
  - Check signal integrity / equalization
  - Run PCIe stress under reduced link speed

### 3. Thermal throttling / power issue
- **Confidence:** 80%
- **Evidence:** Temperature reached 95.0C
- **Recommended Next Steps:**
  - Verify thermal sensors and limits
  - Run workload with power capping
  - Inspect cooling and airflow
