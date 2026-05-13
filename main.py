"""
main.py — Industry 4.0 Carbon Emission Digital Twin
Architecture: Excel → Python → BaSyx → Docker → AAS → Dashboard

Pipeline:
  1. ETL     — Read Excel, parse machine specs + time-series
  2. Carbon  — Scope 1 & 2 calculations (GHG Protocol / IPCC AR6)
  3. LCA     — Lifecycle Assessment (ISO 14040/14044)
  4. AI/ML   — Forecasting, anomaly detection, optimization
  5. AAS     — Build hierarchical Asset Administration Shell
  6. BaSyx   — Push to Eclipse BaSyx server (Docker)
  7. Export  — Save JSON + CSV results
"""
import sys, os, json, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.etl.loader        import load_all_machines, MACHINE_SPECS
from backend.carbon.calculator import calculate_machine, calculate_factory
from backend.lca.lifecycle     import calc_lca_total
from backend.ai.analytics      import (forecast_emissions, detect_anomalies,
                                        optimization_insights, comparative_analytics,
                                        predictive_maintenance)
from backend.aas.builder       import build_full_aas_environment, save_aas_json
from backend.api.basyx_connector import BaSyxConnector

BASYX_URL  = "http://localhost:8081"
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "data/output")

def section(title):
    print(f"\n{'═'*60}\n  {title}\n{'═'*60}")

def run(push_to_basyx=True):
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # ── STEP 1: ETL ───────────────────────────────────────────
    section("STEP 1 — ETL: Loading Excel Data")
    ts_data = load_all_machines()
    for m_id, df in ts_data.items():
        print(f"  Machine {m_id}: {len(df)} rows | avg_load={df['total_load'].mean():.2f}kW | total_pcs={df['production_pcs'].sum():.0f}")

    # ── STEP 2: Carbon Calculations ───────────────────────────
    section("STEP 2 — Carbon: Scope 1 & Scope 2")
    machine_results = {}
    for m_id in [1,2,3]:
        res = calculate_machine(m_id, ts_data[m_id])
        machine_results[m_id] = res
        print(f"  Machine {m_id}: S1={res['scope1']['scope1_kg_co2e']:.1f}kg | S2={res['scope2']['scope2_kg_co2e']:.1f}kg | Total={res['kpis']['total_kg_co2e']:.1f}kg | Intensity={res['kpis']['emission_intensity_kg_per_pcs']:.6f}kg/pcs")

    factory = calculate_factory(machine_results)
    print(f"\n  FACTORY TOTAL: {factory['total_tco2e']:.6f} tCO2e | S1={factory['scope1_pct']}% | S2={factory['scope2_pct']}%")

    # ── STEP 3: LCA ───────────────────────────────────────────
    section("STEP 3 — Lifecycle Assessment (ISO 14040)")
    lca_results = {}
    for m_id in [1,2,3]:
        daily_kg = machine_results[m_id]['kpis']['total_kg_co2e']
        lca = calc_lca_total(m_id, daily_kg)
        lca_results[m_id] = lca
        print(f"  Machine {m_id}: Embodied={lca['embodied']['embodied_kg_co2e']}kg | Ops/yr={lca['operational']['annual_kg_co2e']:.1f}kg | Score={lca['sustainability_score']}/100")

    # ── STEP 4: AI/ML ─────────────────────────────────────────
    section("STEP 4 — AI/ML: Forecasting + Anomaly Detection")
    ai_results = {}
    for m_id in [1,2,3]:
        ts = ts_data[m_id]
        daily_emissions = [machine_results[m_id]['kpis']['total_kg_co2e'] * (0.95 + 0.1*i/4) for i in range(2)]
        fc   = forecast_emissions(daily_emissions, forecast_days=5)
        anom = detect_anomalies(ts, 'total_load')
        maint= predictive_maintenance(ts, m_id)
        ai_results[m_id] = {'forecast':fc,'anomaly':anom,'maintenance':maint}
        print(f"  Machine {m_id}: Trend={fc['trend']} | Anomalies={anom['anomaly_count_zscore']} | Maintenance={maint['maintenance_risk']}")

    insights = optimization_insights(machine_results)
    comparative = comparative_analytics(machine_results)
    print(f"\n  Best machine: M{comparative['best_machine']} | Worst: M{comparative['worst_machine']} | Improvement potential: {comparative['improvement_potential_pct']}%")
    print(f"  Top insight: {insights[0]['insight'][:80]}...")

    # ── STEP 5: Build AAS ─────────────────────────────────────
    section("STEP 5 — AAS: Building Hierarchical Digital Twin")
    aas_env = build_full_aas_environment(machine_results, lca_results, ai_results, factory)
    n_shells = len(aas_env['assetAdministrationShells'])
    n_sms    = len(aas_env['submodels'])
    print(f"  Shells: {n_shells} | Submodels: {n_sms}")
    for sm in aas_env['submodels']:
        print(f"    └─ {sm['idShort']:<45} ({len(sm['submodelElements'])} elements)")

    aas_path = os.path.join(OUTPUT_DIR, "industry40_aas.json")
    save_aas_json(aas_env, aas_path)

    # Save full results JSON for dashboard
    full_results = {
        'machines': {str(k):{
            'scope1_kg':   v['scope1']['scope1_kg_co2e'],
            'scope2_kg':   v['scope2']['scope2_kg_co2e'],
            'total_kg':    v['kpis']['total_kg_co2e'],
            'total_tco2e': v['kpis']['total_tco2e'],
            'intensity':   v['kpis']['emission_intensity_kg_per_pcs'],
            'oee_pct':     v['energy_profile']['oee_pct'],
            'avg_load_kw': v['energy_profile']['avg_load_kw'],
            'lca_total_tco2e': lca_results[k]['total_lifecycle_tco2e'],
            'sustainability_score': lca_results[k]['sustainability_score'],
            'maintenance_risk': ai_results[k]['maintenance']['maintenance_risk'],
            'emission_trend': ai_results[k]['forecast']['trend'],
            'daily_prod': v['daily']['production'],
            'daily_load': v['daily']['avg_load'],
        } for k,v in machine_results.items()},
        'factory': factory,
        'insights': insights[:5],
        'comparative': comparative,
    }
    results_path = os.path.join(OUTPUT_DIR, "full_results.json")
    with open(results_path,'w') as f:
        json.dump(full_results, f, indent=2)
    print(f"  Results saved: {results_path}")

    # ── STEP 6: BaSyx Push ────────────────────────────────────
    if push_to_basyx:
        section("STEP 6 — BaSyx: Pushing to Docker AAS Server")
        conn = BaSyxConnector(BASYX_URL)
        if conn.check_connection():
            conn.push_environment(aas_env)
        else:
            print("  BaSyx not reachable — run: docker-compose up -d")
    else:
        section("STEP 6 — BaSyx push skipped (--no-push)")

    # ── Summary ───────────────────────────────────────────────
    section("PIPELINE COMPLETE")
    print(f"  AAS JSON:       {aas_path}")
    print(f"  Full Results:   {results_path}")
    print(f"  Dashboard:      dashboard/index.html")
    print(f"  BaSyx API:      http://localhost:8081/submodels")
    print(f"  BaSyx UI:       http://localhost:3000")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-push", action="store_true")
    args = parser.parse_args()
    run(push_to_basyx=not args.no_push)
