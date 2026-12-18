# CARYE-AIJ-FERMTSEA v1.0 — Phase 4 Synthetic Policy Simulation Report

*Classification: `model_generated_estimate` / `synthetic_scenario` | Causal Claims: **NONE***

## Baseline Snapshot (Synthetic Pilot, n = 26 Tables / 5,102 Rows)
- Average seasonal downtime: **14.73 days** (repair turnaround: **9.65 days**)
- Service-desert exposure: **45.5%** of synthetic access scenarios
- Shared-equipment utilisation: **54.6%** | Elite-capture risk flag: **23.0%**
- Enterprise delayed-payment risk flag: **26.0%**
- Paid apprenticeship average allowance (simulated): **IDR 2,316,891/month** (`UU 27/2026` compliant)

## Counterfactual Scenarios
| ID | Lever | Baseline | Modeled | Unit | Assumption Class |
| --- | --- | ---: | ---: | --- | --- |
| `SIM-S1-MOBILE-REPAIR` | Mobile repair-route dispatch into service deserts | 14.73 | 10.01 | `days_downtime` | `model_generated_estimate` |
| `SIM-S2-SHARED-RENTAL-FAIRNESS` | Transparent queue + published fee schedule enforcement | 23.0 | 8.0 | `elite_capture_flag_pct` | `model_generated_estimate` |
| `SIM-S3-RESERVE-ADEQUACY` | Ring-fenced 15% minimum maintenance reserve | 15.8 | 17.6 | `reserve_share_of_gross_rev_pct` | `model_generated_estimate` |
| `SIM-S4-PAID-APPRENTICESHIPS` | UU 27/2026 compliant paid apprenticeships (JKK/JKM + written contract) | 200 | 200 | `compliant_slots_sim` | `model_generated_estimate` |
| `SIM-S5-ANTI-COUNTERFEIT-TRACE` | Batch traceability & registration check gate (Permentan 43/2019 & 01/2019) | 100.0 | 100.0 | `verified_batch_pct` | `model_generated_estimate` |
| `SIM-S6-DELAYED-PAYMENT-SHIELD` | Cooperative escrow & BPSK/mediation redress | 26.0 | 11.7 | `delayed_pay_risk_pct` | `model_generated_estimate` |
| `SIM-S7-IRRIGATION-TAIL-END` | Scheduled preventive pump/valve service for tail-end farmers | 100.0 | 100.0 | `tail_end_protected_pct` | `model_generated_estimate` |
| `SIM-S8-B3-SAFE-ROUTING` | Licensed B3 waste handoff (PP 22/2021) + zero safety-part reuse | 100.0 | 100.0 | `licensed_b3_pct` | `model_generated_estimate` |

## Important Epistemic Limit
All counterfactual shifts above reflect parameterized synthetic sensitivity tests, **not** observed Indonesian program impact. Causal claims require a verified empirical evaluation design (e.g., stepped-wedge or matched cooperative pilot) with human and institutional approval.
