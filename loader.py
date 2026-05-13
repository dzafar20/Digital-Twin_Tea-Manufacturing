"""
ETL Layer — Excel → Pandas Pipeline
Reads Carbon_Emission_Data.xlsx, parses machine specs and time-series data.
Architecture: Excel → Python (ETL) → Carbon/LCA/AI engines
"""
import pandas as pd
import numpy as np
from pathlib import Path

EXCEL_PATH = Path(__file__).parent.parent.parent / "data/excel/Carbon_Emission_Data.xlsx"

MACHINE_SPECS = {
    1: {'var_sheet':'Data Variables - Machine 1','day_sheets':['Day 1 - MC1','Day 2 - MC1'],
        'electricity_kwh':216,'oee':95,'power_kw':10,'idle_kw':6,'op_hrs':18,'idle_hrs':6,
        'fuel_liters':200,'fuel_type':'Diesel','production_day':37800,'hvac_kw':70,
        'elec_grid_pct':0.95,'elec_gen_pct':0.05,'workers':'1 Operator 3 Packers',
        'packaging':'Laminate Reel (12.5% PET, 12.5% MPET, 75% PE)'},
    2: {'var_sheet':'Data Variables - Machine 2','day_sheets':['Day1 - MC2','Day 2 - MC2'],
        'electricity_kwh':216,'oee':95,'power_kw':10,'idle_kw':6,'op_hrs':18,'idle_hrs':6,
        'fuel_liters':200,'fuel_type':'Diesel','production_day':37800,'hvac_kw':70,
        'elec_grid_pct':0.95,'elec_gen_pct':0.05,'workers':'1 Operator 3 Packers',
        'packaging':'Laminate Reel (12.5% PET, 12.5% MPET, 75% PE)'},
    3: {'var_sheet':'Data Variables - Machine 3','day_sheets':['Day 1 - MC3','Day 2 - MC3'],
        'electricity_kwh':84,'oee':94,'power_kw':4,'idle_kw':2,'op_hrs':18,'idle_hrs':6,
        'fuel_liters':200,'fuel_type':'Diesel','production_day':124200,'hvac_kw':70,
        'elec_grid_pct':0.95,'elec_gen_pct':0.05,'workers':'2 Operator 1 Helper',
        'packaging':'Inner Liner Laminate (PET 25% MCPP 75%) + Card Box'},
}

def load_timeseries(machine_id: int) -> pd.DataFrame:
    """Load and clean time-series load/production data for one machine."""
    xl = pd.ExcelFile(EXCEL_PATH)
    frames = []
    for day_num, sheet in enumerate(MACHINE_SPECS[machine_id]['day_sheets'], 1):
        df = pd.read_excel(xl, sheet_name=sheet, header=0)
        df = df.iloc[:, :6]
        df.columns = ['timestamp','machine_load','secondary_load','total_load','production_kg','production_pcs']
        df['total_load']      = pd.to_numeric(df['total_load'], errors='coerce')
        df['production_pcs']  = pd.to_numeric(df['production_pcs'], errors='coerce').fillna(0)
        df['machine_load']    = pd.to_numeric(df['machine_load'], errors='coerce')
        df['secondary_load']  = pd.to_numeric(df['secondary_load'], errors='coerce').fillna(0)
        df = df.dropna(subset=['total_load'])
        df['day'] = day_num
        df['machine_id'] = machine_id
        df['row_idx'] = range(len(df))
        frames.append(df)
    return pd.concat(frames, ignore_index=True)

def load_all_machines() -> dict:
    """Load time-series for all 3 machines. Returns {machine_id: DataFrame}."""
    return {m_id: load_timeseries(m_id) for m_id in [1, 2, 3]}

def get_spec(machine_id: int) -> dict:
    return MACHINE_SPECS[machine_id]
