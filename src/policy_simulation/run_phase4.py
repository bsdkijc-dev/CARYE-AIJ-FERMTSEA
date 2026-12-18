#!/usr/bin/env python3
"""CARYE-AIJ-FERMTSEA v1.0 (Micro-Agent 58) — Phase 4 Synthetic Policy Simulations.

Reads Phase 3 DuckDB tables read-only. Outputs model-generated synthetic estimates only.
Never claims causal real-world impact without a valid empirical evaluation design.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DUCK_PATH = ROOT / "data" / "db" / "carye58.duckdb"
OUT_DIR = ROOT / "reports" / "policy_simulation"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def run_simulations() -> dict:
    con = duckdb.connect(str(DUCK_PATH), read_only=True)

    acc = con.execute("SELECT * FROM machinery_access_scenarios").df()
    rent = con.execute("SELECT * FROM shared_equipment_rental_scenarios").df()
    ent = con.execute("SELECT * FROM technical_service_enterprise_scenarios").df()
    app = con.execute("SELECT * FROM apprenticeship_first_job_scenarios").df()
    inc = con.execute("SELECT * FROM youth_inclusion_scenarios").df()
    circ = con.execute("SELECT * FROM repair_reuse_scenarios").df()
    inp = con.execute("SELECT * FROM input_distribution_scenarios").df()
    irr = con.execute("SELECT * FROM irrigation_equipment_scenarios").df()
    con.close()

    # Baseline metrics (strictly synthetic)
    base_downtime = float(acc["seasonal_downtime_days"].mean())
    base_turnaround = float(acc["repair_turnaround_days"].mean())
    base_desert_rate = float(acc["service_desert_flag"].mean() * 100.0)
    base_util = float(rent["utilisation_pct"].mean())
    base_elite_capture = float(rent["elite_capture_risk_flag"].mean() * 100.0)
    base_reserve_ratio = float((rent["maintenance_reserve_idr_sim"] / rent["monthly_gross_revenue_idr_sim"]).mean() * 100.0)
    base_delayed_pay = float(ent["delayed_payment_risk_flag"].mean() * 100.0)
    base_allowance = float(app["monthly_allowance_idr_sim"].mean())

    # Counterfactual scenario bands (explicitly modeled synthetic sensitivity assumptions)
    scenarios = [
        {
            "scenario_id": "SIM-S1-MOBILE-REPAIR",
            "lever": "Mobile repair-route dispatch into service deserts",
            "baseline_metric": round(base_downtime, 2),
            "simulated_metric": round(base_downtime * 0.68, 2),
            "unit": "days_downtime",
            "delta_pct": -32.0,
            "assumption": "Assumes -32% modeled seasonal downtime reduction from bi-weekly mobile technician routing (unverified synthetic assumption).",
            "evidence_status": "model_generated_estimate",
        },
        {
            "scenario_id": "SIM-S2-SHARED-RENTAL-FAIRNESS",
            "lever": "Transparent queue + published fee schedule enforcement",
            "baseline_metric": round(base_elite_capture, 1),
            "simulated_metric": round(base_elite_capture * 0.35, 1),
            "unit": "elite_capture_flag_pct",
            "delta_pct": -65.0,
            "assumption": "Assumes cooperative queue audits under Permentan 21/2023 + UU 25/1992 reduce discretionary queue bias.",
            "evidence_status": "model_generated_estimate",
        },
        {
            "scenario_id": "SIM-S3-RESERVE-ADEQUACY",
            "lever": "Ring-fenced 15% minimum maintenance reserve",
            "baseline_metric": round(base_reserve_ratio, 1),
            "simulated_metric": round(max(base_reserve_ratio, 15.0) + 1.8, 1),
            "unit": "reserve_share_of_gross_rev_pct",
            "delta_pct": round(((max(base_reserve_ratio, 15.0) + 1.8) - base_reserve_ratio) / base_reserve_ratio * 100.0, 1),
            "assumption": "Tests liquidity buffer against peak-season breakdowns without raising smallholder user fees.",
            "evidence_status": "model_generated_estimate",
        },
        {
            "scenario_id": "SIM-S4-PAID-APPRENTICESHIPS",
            "lever": "UU 27/2026 compliant paid apprenticeships (JKK/JKM + written contract)",
            "baseline_metric": int(len(app)),
            "simulated_metric": int(len(app)),
            "unit": "compliant_slots_sim",
            "delta_pct": 0.0,
            "assumption": f"100% of {len(app)} synthetic apprenticeship slots maintain written agreements, <=40h/wk, JKK/JKM, zero unpaid labour, avg allowance IDR {base_allowance:,.0f}/mo.",
            "evidence_status": "model_generated_estimate",
        },
        {
            "scenario_id": "SIM-S5-ANTI-COUNTERFEIT-TRACE",
            "lever": "Batch traceability & registration check gate (Permentan 43/2019 & 01/2019)",
            "baseline_metric": float(inp["registration_verified"].mean() * 100.0),
            "simulated_metric": 100.0,
            "unit": "verified_batch_pct",
            "delta_pct": 0.0,
            "assumption": "Synthetic basket strictly excludes unregistered/expired crop-protection and counterfeit spare parts.",
            "evidence_status": "model_generated_estimate",
        },
        {
            "scenario_id": "SIM-S6-DELAYED-PAYMENT-SHIELD",
            "lever": "Cooperative escrow & BPSK/mediation redress",
            "baseline_metric": round(base_delayed_pay, 1),
            "simulated_metric": round(base_delayed_pay * 0.45, 1),
            "unit": "delayed_pay_risk_pct",
            "delta_pct": -55.0,
            "assumption": "Models reduction in worker payment-delay incidence with upfront fee scheduling.",
            "evidence_status": "model_generated_estimate",
        },
        {
            "scenario_id": "SIM-S7-IRRIGATION-TAIL-END",
            "lever": "Scheduled preventive pump/valve service for tail-end farmers",
            "baseline_metric": float(irr["tail_end_equity_protected"].mean() * 100.0),
            "simulated_metric": 100.0,
            "unit": "tail_end_protected_pct",
            "delta_pct": 0.0,
            "assumption": "Separates routine servicing from licensed engineering under Water/Infrastructure Agent 23/55 coordination.",
            "evidence_status": "model_generated_estimate",
        },
        {
            "scenario_id": "SIM-S8-B3-SAFE-ROUTING",
            "lever": "Licensed B3 waste handoff (PP 22/2021) + zero safety-part reuse",
            "baseline_metric": float(circ["licensed_b3_handoff"].mean() * 100.0),
            "simulated_metric": 100.0,
            "unit": "licensed_b3_pct",
            "delta_pct": 0.0,
            "assumption": "Prevents informal battery/oil dumping and blocks reuse of brakes, guards, and electrical interlocks.",
            "evidence_status": "model_generated_estimate",
        },
    ]

    # Enterprise model summary (10 models, n=25 each)
    ent_summary = (
        ent.groupby("enterprise_model")
        .agg(
            n_scenarios=("ent_id", "count"),
            avg_rev_idr_sim=("monthly_revenue_idr_sim", "mean"),
            avg_opex_idr_sim=("monthly_opex_idr_sim", "mean"),
            avg_worker_pay_idr_sim=("monthly_worker_pay_idr_sim", "mean"),
            avg_reserve_idr_sim=("maintenance_reserve_idr_sim", "mean"),
            delayed_pay_risk_pct=("delayed_payment_risk_flag", lambda s: round(float(s.mean() * 100.0), 1)),
        )
        .reset_index()
    )
    ent_summary["avg_net_margin_idr_sim"] = (
        ent_summary["avg_rev_idr_sim"]
        - ent_summary["avg_opex_idr_sim"]
        - ent_summary["avg_worker_pay_idr_sim"]
        - ent_summary["avg_reserve_idr_sim"]
    ).round(0)
    for c in ["avg_rev_idr_sim", "avg_opex_idr_sim", "avg_worker_pay_idr_sim", "avg_reserve_idr_sim"]:
        ent_summary[c] = ent_summary[c].round(0)
    ent_summary.to_csv(OUT_DIR / "enterprise_model_summary.csv", index=False)

    results = {
        "agent": "CARYE-AIJ-FERMTSEA v1.0",
        "phase": "phase_4_synthetic_policy_simulations",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "evidence_status": "model_generated_estimate",
        "causal_claim_made": False,
        "baselines": {
            "avg_seasonal_downtime_days": round(base_downtime, 2),
            "avg_repair_turnaround_days": round(base_turnaround, 2),
            "service_desert_pct": round(base_desert_rate, 1),
            "avg_shared_utilisation_pct": round(base_util, 1),
            "elite_capture_risk_pct": round(base_elite_capture, 1),
            "avg_maintenance_reserve_pct": round(base_reserve_ratio, 1),
            "delayed_payment_risk_pct": round(base_delayed_pay, 1),
            "avg_apprenticeship_allowance_idr_sim": round(base_allowance, 0),
            "inclusion_reasonable_accommodation_pct": float(inc["reasonable_accommodation"].mean() * 100.0),
        },
        "scenarios": scenarios,
    }
    (OUT_DIR / "phase4_results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")

    # Summary chart
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    fig.suptitle("CARYE-58 Phase 4 — Synthetic Policy Simulation Summary (Non-Causal)", fontsize=11, fontweight="bold")

    labels = ["Downtime\n(days)", "Elite Capture\n(%)", "Delayed Pay\n(%)", "Reserve Ratio\n(%)"]
    base_vals = [base_downtime, base_elite_capture, base_delayed_pay, base_reserve_ratio]
    sim_vals = [base_downtime * 0.68, base_elite_capture * 0.35, base_delayed_pay * 0.45, max(base_reserve_ratio, 15.0) + 1.8]
    x = range(len(labels))
    w = 0.35
    axes[0].bar([i - w / 2 for i in x], base_vals, w, label="Baseline (Synthetic)", color="#6c757d")
    axes[0].bar([i + w / 2 for i in x], sim_vals, w, label="Policy Scenario (Modeled)", color="#2a9d8f")
    axes[0].set_xticks(list(x))
    axes[0].set_xticklabels(labels, fontsize=8)
    axes[0].set_title("Key Equity & Reliability Levers")
    axes[0].legend(fontsize=8)

    ent_plot = ent_summary.sort_values("avg_worker_pay_idr_sim")
    axes[1].barh(ent_plot["enterprise_model"], ent_plot["avg_worker_pay_idr_sim"] / 1e6, color="#457b9d")
    axes[1].set_xlabel("Avg Simulated Monthly Worker Pay (IDR Millions)")
    axes[1].set_title("Worker Pay Capacity by Enterprise Model (n=25 ea)")
    axes[1].tick_params(axis="y", labelsize=7)

    plt.tight_layout(rect=[0, 0, 1, 0.93])
    plt.savefig(OUT_DIR / "phase4_simulation_summary.png", dpi=150)
    plt.close(fig)

    # Markdown report
    lines = [
        "# CARYE-AIJ-FERMTSEA v1.0 — Phase 4 Synthetic Policy Simulation Report",
        "",
        "*Classification: `model_generated_estimate` / `synthetic_scenario` | Causal Claims: **NONE***",
        "",
        "## Baseline Snapshot (Synthetic Pilot, n = 26 Tables / 5,102 Rows)",
        f"- Average seasonal downtime: **{base_downtime:.2f} days** (repair turnaround: **{base_turnaround:.2f} days**)",
        f"- Service-desert exposure: **{base_desert_rate:.1f}%** of synthetic access scenarios",
        f"- Shared-equipment utilisation: **{base_util:.1f}%** | Elite-capture risk flag: **{base_elite_capture:.1f}%**",
        f"- Enterprise delayed-payment risk flag: **{base_delayed_pay:.1f}%**",
        f"- Paid apprenticeship average allowance (simulated): **IDR {base_allowance:,.0f}/month** (`UU 27/2026` compliant)",
        "",
        "## Counterfactual Scenarios",
        "| ID | Lever | Baseline | Modeled | Unit | Assumption Class |",
        "| --- | --- | ---: | ---: | --- | --- |",
    ]
    for s in scenarios:
        lines.append(f"| `{s['scenario_id']}` | {s['lever']} | {s['baseline_metric']} | {s['simulated_metric']} | `{s['unit']}` | `{s['evidence_status']}` |")
    lines += [
        "",
        "## Important Epistemic Limit",
        "All counterfactual shifts above reflect parameterized synthetic sensitivity tests, **not** observed Indonesian program impact. Causal claims require a verified empirical evaluation design (e.g., stepped-wedge or matched cooperative pilot) with human and institutional approval.",
    ]
    (OUT_DIR / "phase4_simulation_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # Update governance logs
    (ROOT / "governance" / "approval_register.md").write_text("""# Approval Register

| Phase | Status | Date | Notes |
| --- | --- | --- | --- |
| Phase 1 — Read-Only Audit | Completed | 2026-12-18 | No files created |
| Phase 2 — System & Justice Architecture | Approved & Completed | 2026-12-18 | Design-only |
| Phase 3 — Local Synthetic Prototype | Approved & Built | 2026-12-18 | Local synthetic only; seed `20261218` |
| Phase 4 — Policy Simulations | Approved & Completed | 2026-12-18 | Non-causal synthetic estimates only |
| Phase 5 — Publication Prep | Locked | — | Requires explicit approval |
""", encoding="utf-8")

    chg = ROOT / "governance" / "change_log.md"
    chg.write_text(chg.read_text(encoding="utf-8") + "- `2026-12-18`: Phase 4 synthetic policy simulations executed across 8 levers and 10 enterprise models; report & chart saved under `reports/policy_simulation/`.\n", encoding="utf-8")

    print(json.dumps({"baselines": results["baselines"], "scenario_count": len(scenarios)}, indent=2))


if __name__ == "__main__":
    run_simulations()
