"""
Carbon Emission Calculator — Scope 1 & Scope 2
GHG Protocol Corporate Standard + IPCC AR6 + IEA 2023
Architecture: ETL → Carbon Calculator → AAS Payload
"""
import pandas as pd
import numpy as np
from backend.etl.loader import MACHINE_SPECS

# ── Emission Factors ──────────────────────────────────────────────────────────
EF = {
    # Scope 1 — Fuel combustion (IPCC AR6)
    'diesel_kg_co2e_per_liter':   2.68,
    'natural_gas_kg_co2e_per_kwh': 0.2018,
    'lpg_kg_co2e_per_kwh':        0.2143,
    # Scope 2 — Electricity (IEA 2023, EU average)
    'grid_kg_co2e_per_kwh':        0.2330,
    'generator_kg_co2e_per_kwh':   0.4500,   # onsite diesel generator
    'solar_kg_co2e_per_kwh':       0.0410,   # lifecycle
    'wind_kg_co2e_per_kwh':        0.0110,
    # HVAC
    'hvac_kg_co2e_per_kwh':        0.2330,
    # Human (commute + activity)
    'human_kg_co2e_per_person_day': 2.5,
    # Packaging embodied carbon (kg CO2e per kg material)
    'pet_kg_co2e_per_kg':          3.14,
    'pe_kg_co2e_per_kg':           1.80,
    'mcpp_kg_co2e_per_kg':         2.10,
    'cardboard_kg_co2e_per_kg':    0.98,
    # Conversion
    'kg_to_tonnes': 0.001,
}

def calc_scope1(spec: dict) -> dict:
    """
    Scope 1 — Direct emissions from diesel combustion.
    Formula: E_scope1 = fuel_liters × EF_diesel
    """
    fuel_liters = spec['fuel_liters']
    ef = EF['diesel_kg_co2e_per_liter']
    scope1_kg = fuel_liters * ef
    return {
        'fuel_type':       spec['fuel_type'],
        'fuel_liters':     fuel_liters,
        'ef_kg_per_liter': ef,
        'scope1_kg_co2e':  round(scope1_kg, 4),
        'scope1_tco2e':    round(scope1_kg * EF['kg_to_tonnes'], 6),
        'standard':        'IPCC AR6',
    }

def calc_scope2(spec: dict) -> dict:
    """
    Scope 2 — Indirect emissions from purchased electricity.
    Formula: E_scope2 = (grid_kwh × EF_grid) + (gen_kwh × EF_gen) + (hvac_kwh × EF_hvac)
    Sources: 95% grid, 5% onsite diesel generator + HVAC load
    """
    elec_kwh   = spec['electricity_kwh']
    grid_kwh   = elec_kwh * spec['elec_grid_pct']
    gen_kwh    = elec_kwh * spec['elec_gen_pct']
    hvac_kwh   = spec['hvac_kw'] * spec['op_hrs']

    grid_kg  = grid_kwh  * EF['grid_kg_co2e_per_kwh']
    gen_kg   = gen_kwh   * EF['generator_kg_co2e_per_kwh']
    hvac_kg  = hvac_kwh  * EF['hvac_kg_co2e_per_kwh']
    scope2_kg = grid_kg + gen_kg + hvac_kg

    return {
        'electricity_kwh':      elec_kwh,
        'grid_kwh':             round(grid_kwh, 2),
        'generator_kwh':        round(gen_kwh, 2),
        'hvac_kwh':             round(hvac_kwh, 2),
        'grid_kg_co2e':         round(grid_kg, 4),
        'generator_kg_co2e':    round(gen_kg, 4),
        'hvac_kg_co2e':         round(hvac_kg, 4),
        'scope2_kg_co2e':       round(scope2_kg, 4),
        'scope2_tco2e':         round(scope2_kg * EF['kg_to_tonnes'], 6),
        'ef_grid':              EF['grid_kg_co2e_per_kwh'],
        'standard':             'IEA 2023',
    }

def calc_energy_profile(spec: dict, ts: pd.DataFrame) -> dict:
    """
    Machine energy profile — actual vs theoretical.
    Formula: E_expected = (Pi × tc) + (Pu × tidle)
    Deviation = (Measured - Expected) / Expected × 100
    """
    expected_kwh = (spec['power_kw'] * spec['op_hrs']) + \
                   (spec['idle_kw']  * spec['idle_hrs'])
    measured_kwh = spec['electricity_kwh']
    deviation_pct = ((measured_kwh - expected_kwh) / expected_kwh * 100) if expected_kwh > 0 else 0

    avg_load = float(ts['total_load'].mean())
    max_load = float(ts['total_load'].max())
    min_load = float(ts['total_load'].min())
    load_std = float(ts['total_load'].std())

    return {
        'power_rating_kw':   spec['power_kw'],
        'idle_power_kw':     spec['idle_kw'],
        'operating_hours':   spec['op_hrs'],
        'idle_hours':        spec['idle_hrs'],
        'expected_kwh':      round(expected_kwh, 2),
        'measured_kwh':      measured_kwh,
        'deviation_pct':     round(deviation_pct, 2),
        'avg_load_kw':       round(avg_load, 3),
        'max_load_kw':       round(max_load, 3),
        'min_load_kw':       round(min_load, 3),
        'load_std_kw':       round(load_std, 3),
        'oee_pct':           spec['oee'],
    }

def calc_emission_kpis(scope1: dict, scope2: dict, ts: pd.DataFrame) -> dict:
    """Compute sustainability KPIs."""
    total_kg  = scope1['scope1_kg_co2e'] + scope2['scope2_kg_co2e']
    total_pcs = float(ts['production_pcs'].sum())
    total_kg_prod = float(ts['production_kg'].sum()) if 'production_kg' in ts.columns else 0

    return {
        'total_kg_co2e':                    round(total_kg, 4),
        'total_tco2e':                      round(total_kg * EF['kg_to_tonnes'], 6),
        'total_production_pcs':             int(total_pcs),
        'total_production_kg':              round(total_kg_prod, 2),
        'emission_intensity_kg_per_pcs':    round(total_kg / total_pcs, 6) if total_pcs > 0 else 0,
        'emission_intensity_kg_per_kg_prod':round(total_kg / total_kg_prod, 4) if total_kg_prod > 0 else 0,
        'scope1_share_pct':                 round(scope1['scope1_kg_co2e'] / total_kg * 100, 1),
        'scope2_share_pct':                 round(scope2['scope2_kg_co2e'] / total_kg * 100, 1),
    }

def calculate_machine(machine_id: int, ts: pd.DataFrame) -> dict:
    """Full carbon calculation for one machine. Returns complete result dict."""
    spec   = MACHINE_SPECS[machine_id]
    s1     = calc_scope1(spec)
    s2     = calc_scope2(spec)
    energy = calc_energy_profile(spec, ts)
    kpis   = calc_emission_kpis(s1, s2, ts)

    return {
        'machine_id':     machine_id,
        'scope1':         s1,
        'scope2':         s2,
        'energy_profile': energy,
        'kpis':           kpis,
        'daily': {
            'production': ts.groupby('day')['production_pcs'].sum().round(0).astype(int).to_dict(),
            'avg_load':   ts.groupby('day')['total_load'].mean().round(3).to_dict(),
        },
    }

def calculate_factory(machine_results: dict) -> dict:
    """Aggregate all machines into factory-level metrics."""
    total_s1 = sum(r['scope1']['scope1_kg_co2e'] for r in machine_results.values())
    total_s2 = sum(r['scope2']['scope2_kg_co2e'] for r in machine_results.values())
    total    = total_s1 + total_s2
    total_pcs = sum(r['kpis']['total_production_pcs'] for r in machine_results.values())
    return {
        'scope1_kg_co2e':      round(total_s1, 4),
        'scope2_kg_co2e':      round(total_s2, 4),
        'total_kg_co2e':       round(total, 4),
        'total_tco2e':         round(total * 0.001, 6),
        'total_production_pcs': total_pcs,
        'avg_intensity':        round(total / total_pcs, 8) if total_pcs > 0 else 0,
        'scope1_pct':           round(total_s1 / total * 100, 1),
        'scope2_pct':           round(total_s2 / total * 100, 1),
    }
