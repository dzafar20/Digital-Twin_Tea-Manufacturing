"""
Lifecycle Assessment (LCA) — Updated with Real Machine Data
ISO 14040/14044

Real inputs:
  - Machine weight: 1,000 kg each
  - M1 & M2 material: 80% Iron + 20% Stainless Steel
  - M3 material: 100% Stainless Steel
  - Spare parts/yr: M1=240/2000, M2=400/2000, M3=80/1200
  - Design life: 15 years
  - Actual life: M1=21yr, M2=18yr, M3=7yr

Emission factors:
  - Iron:             1.91 kg CO2e/kg  (World Steel 2023)
  - Stainless Steel:  6.15 kg CO2e/kg  (ISSF 2023)
  - Recycling credit: 1.46 kg CO2e/kg  (scrap steel)
"""

# ── Real Machine LCA Data ─────────────────────────────────────────────────────
MACHINE_LCA = {
    1: {
        'weight_kg':        1000,
        'material':         {'iron': 0.80, 'stainless_steel': 0.20},
        'spare_parts_yr':   240,
        'spare_parts_life': 2000,
        'design_life_yr':   15,
        'actual_life_yr':   21,
    },
    2: {
        'weight_kg':        1000,
        'material':         {'iron': 0.80, 'stainless_steel': 0.20},
        'spare_parts_yr':   400,
        'spare_parts_life': 2000,
        'design_life_yr':   15,
        'actual_life_yr':   18,
    },
    3: {
        'weight_kg':        1000,
        'material':         {'iron': 0.00, 'stainless_steel': 1.00},
        'spare_parts_yr':   80,
        'spare_parts_life': 1200,
        'design_life_yr':   15,
        'actual_life_yr':   7,
    },
}

# ── Emission Factors ──────────────────────────────────────────────────────────
EF = {
    'iron_kg_co2e_per_kg':   1.91,   # World Steel 2023
    'ss_kg_co2e_per_kg':     6.15,   # ISSF 2023
    'recycle_credit_per_kg': 1.46,   # scrap steel credit
    'avg_part_weight_kg':    0.50,   # avg spare part weight
    'waste_pct':             0.20,   # 20% non-recyclable waste
}

def calc_embodied_carbon(machine_id: int) -> dict:
    """Manufacturing phase — material-based embodied carbon."""
    m   = MACHINE_LCA[machine_id]
    w   = m['weight_kg']
    mat = m['material']
    iron_kg = w * mat.get('iron', 0)
    ss_kg   = w * mat.get('stainless_steel', 0)
    embodied_kg = (iron_kg * EF['iron_kg_co2e_per_kg']) + \
                  (ss_kg   * EF['ss_kg_co2e_per_kg'])
    return {
        'machine_weight_kg':   w,
        'iron_kg':             round(iron_kg, 1),
        'ss_kg':               round(ss_kg, 1),
        'iron_ef':             EF['iron_kg_co2e_per_kg'],
        'ss_ef':               EF['ss_kg_co2e_per_kg'],
        'embodied_kg_co2e':    round(embodied_kg, 2),
        'embodied_tco2e':      round(embodied_kg / 1000, 4),
        'standard':            'ISO 14040 · World Steel 2023 · ISSF 2023',
    }

def calc_operational_carbon(machine_id: int, daily_total_kg: float) -> dict:
    """Operational phase — design vs actual lifetime emissions."""
    m = MACHINE_LCA[machine_id]
    annual_kg      = daily_total_kg * 365
    design_ops_kg  = annual_kg * m['design_life_yr']
    actual_ops_kg  = annual_kg * m['actual_life_yr']
    return {
        'daily_kg_co2e':        round(daily_total_kg, 4),
        'annual_kg_co2e':       round(annual_kg, 2),
        'design_life_yr':       m['design_life_yr'],
        'actual_life_yr':       m['actual_life_yr'],
        'design_ops_kg_co2e':   round(design_ops_kg, 2),
        'actual_ops_kg_co2e':   round(actual_ops_kg, 2),
        'design_ops_tco2e':     round(design_ops_kg / 1000, 4),
        'actual_ops_tco2e':     round(actual_ops_kg / 1000, 4),
        'extra_years':          m['actual_life_yr'] - m['design_life_yr'],
    }

def calc_maintenance_carbon(machine_id: int) -> dict:
    """Maintenance phase — spare parts consumption."""
    m   = MACHINE_LCA[machine_id]
    mat = m['material']
    # Weighted emission factor based on material mix
    avg_ef = (mat.get('iron', 0)            * EF['iron_kg_co2e_per_kg'] +
              mat.get('stainless_steel', 0) * EF['ss_kg_co2e_per_kg'])
    spare_kg_per_yr    = m['spare_parts_yr']   * EF['avg_part_weight_kg'] * avg_ef
    spare_design_kg    = spare_kg_per_yr * m['design_life_yr']
    spare_actual_kg    = spare_kg_per_yr * m['actual_life_yr']
    return {
        'spare_parts_per_yr':       m['spare_parts_yr'],
        'spare_parts_life_total':   m['spare_parts_life'],
        'avg_part_ef_kg_co2e_per_kg': round(avg_ef, 3),
        'spare_kg_co2e_per_yr':     round(spare_kg_per_yr, 2),
        'spare_design_total_kg':    round(spare_design_kg, 2),
        'spare_actual_total_kg':    round(spare_actual_kg, 2),
    }

def calc_disposal_carbon(machine_id: int, embodied_kg: float) -> dict:
    """End-of-life — recycling credit vs waste."""
    m   = MACHINE_LCA[machine_id]
    w   = m['weight_kg']
    recycle_credit_kg = w * EF['recycle_credit_per_kg']
    waste_kg          = embodied_kg * EF['waste_pct']
    net_disposal_kg   = max(0, waste_kg - recycle_credit_kg)
    recyclability_pct = min(100, recycle_credit_kg / embodied_kg * 100)
    return {
        'machine_weight_kg':      w,
        'recycle_credit_kg_co2e': round(recycle_credit_kg, 2),
        'waste_kg_co2e':          round(waste_kg, 2),
        'net_disposal_kg_co2e':   round(net_disposal_kg, 2),
        'recyclability_pct':      round(recyclability_pct, 1),
        'end_of_life_standard':   'ISO 14044',
    }

def calc_lca_total(machine_id: int, daily_total_kg: float) -> dict:
    """Full LCA for one machine — design life AND actual life."""
    m     = MACHINE_LCA[machine_id]
    emb   = calc_embodied_carbon(machine_id)
    ops   = calc_operational_carbon(machine_id, daily_total_kg)
    maint = calc_maintenance_carbon(machine_id)
    disp  = calc_disposal_carbon(machine_id, emb['embodied_kg_co2e'])

    # Design life totals
    lca_design = (emb['embodied_kg_co2e'] +
                  ops['design_ops_kg_co2e'] +
                  maint['spare_design_total_kg'] +
                  disp['net_disposal_kg_co2e'])

    # Actual life totals
    lca_actual = (emb['embodied_kg_co2e'] +
                  ops['actual_ops_kg_co2e'] +
                  maint['spare_actual_total_kg'] +
                  disp['net_disposal_kg_co2e'])

    # Phase shares (actual life)
    phases = {
        'embodied':    emb['embodied_kg_co2e'],
        'operational': ops['actual_ops_kg_co2e'],
        'maintenance': maint['spare_actual_total_kg'],
        'disposal':    disp['net_disposal_kg_co2e'],
    }
    dominant = max(phases, key=phases.get)

    extra_yrs = m['actual_life_yr'] - m['design_life_yr']
    life_status = f"+{extra_yrs} years beyond design" if extra_yrs > 0 else f"{abs(extra_yrs)} years short of design life"

    # Sustainability score (lower LCA per year = better)
    lca_per_yr = lca_actual / m['actual_life_yr']
    score = round(max(0, min(100, 100 - (lca_per_yr / 350000) * 100)), 1)

    return {
        'machine_id':             machine_id,
        'embodied':               emb,
        'operational':            ops,
        'maintenance':            maint,
        'disposal':               disp,
        'lca_design_kg_co2e':     round(lca_design, 2),
        'lca_design_tco2e':       round(lca_design / 1000, 4),
        'lca_actual_kg_co2e':     round(lca_actual, 2),
        'lca_actual_tco2e':       round(lca_actual / 1000, 4),
        'total_lifecycle_kg_co2e':round(lca_actual, 2),
        'total_lifecycle_tco2e':  round(lca_actual / 1000, 4),
        'phase_shares_pct':       {k: round(v/lca_actual*100,1) for k,v in phases.items()},
        'dominant_phase':         dominant,
        'design_life_yr':         m['design_life_yr'],
        'actual_life_yr':         m['actual_life_yr'],
        'extra_years':            extra_yrs,
        'life_status':            life_status,
        'sustainability_score':   score,
        'material_mix':           m['material'],
    }
