"""
AAS Builder — Hierarchical Asset Administration Shell
IEC 63278 AAS Part 2 V3 — JSON schema compatible with Eclipse BaSyx

Hierarchy:
  Factory_AAS
  ├── Factory_Carbon_Submodel
  ├── Factory_LCA_Submodel
  ├── Factory_Energy_Submodel
  ├── Factory_AI_Submodel
  └── Machine_Cluster_AAS
      ├── Machine_1_AAS  (9 submodels each)
      ├── Machine_2_AAS
      └── Machine_3_AAS
"""
import json
import base64
from datetime import datetime

def _b64(s): return base64.urlsafe_b64encode(s.encode()).decode().rstrip("=")

def _prop(id_short, vtype, value, display="", desc="", unit=""):
    p = {"modelType":"Property","idShort":id_short,"valueType":vtype,
         "value":str(value),"category":"VARIABLE"}
    if display: p["displayName"]=[{"language":"en","text":display}]
    if desc:    p["description"] =[{"language":"en","text":desc}]
    if unit:    p["qualifiers"]  =[{"modelType":"Qualifier","type":"unit","valueType":"xs:string","value":unit}]
    return p

def _col(id_short, elements, display=""):
    c = {"modelType":"SubmodelElementCollection","idShort":id_short,"value":elements}
    if display: c["displayName"]=[{"language":"en","text":display}]
    return c

def _submodel(sm_id, id_short, desc, elements):
    return {"modelType":"Submodel","id":sm_id,"idShort":id_short,
            "description":[{"language":"en","text":desc}],
            "administration":{"version":"1","revision":"0"},
            "kind":"Instance","submodelElements":elements}

# ── Machine-level submodels ───────────────────────────────────────────────────

def nameplate_submodel(machine_id, spec):
    sm_id = f"urn:industry40:submodel:machine{machine_id}:nameplate"
    return _submodel(sm_id,"Nameplate","Machine identification and classification",[
        _prop("MachineID",      "xs:int",    machine_id, "Machine ID"),
        _prop("PowerRating",    "xs:float",  spec['power_kw'], "Rated Power","Nameplate power rating","kW"),
        _prop("IdlePower",      "xs:float",  spec['idle_kw'],  "Idle Power","Non-productive power draw","kW"),
        _prop("FuelType",       "xs:string", spec['fuel_type'],"Fuel Type"),
        _prop("OEE_Pct",        "xs:float",  spec['oee'],      "OEE","Overall Equipment Effectiveness","%"),
        _prop("Workers",        "xs:string", spec['workers'],  "Personnel"),
        _prop("Packaging",      "xs:string", spec['packaging'],"Packaging Material"),
        _prop("ElectricitySource","xs:string","95% Grid + 5% Generator","Electricity Source"),
        _prop("ReportingStandard","xs:string","GHG Protocol + IPCC AR6","Reporting Standard"),
    ])

def carbon_submodel(machine_id, res):
    sm_id = f"urn:industry40:submodel:machine{machine_id}:carbon-emissions"
    s1, s2, kpis = res['scope1'], res['scope2'], res['kpis']
    return _submodel(sm_id,"CarbonEmissions","Scope 1 and Scope 2 GHG emissions",[
        _col("Scope1_DirectEmissions", elements=[
            _prop("Scope1_Total_tCO2e","xs:float",s1['scope1_tco2e'],"Scope 1 Total","Diesel combustion","tCO2e"),
            _prop("Scope1_Fuel_Liters","xs:float",s1['fuel_liters'],"Fuel Consumed","Daily diesel consumption","liters"),
            _prop("Scope1_EF",         "xs:float",s1['ef_kg_per_liter'],"Emission Factor","IPCC AR6","kgCO2e/liter"),
            _prop("Scope1_Standard",   "xs:string",s1['standard'],"Standard"),
        ]),
        _col("Scope2_IndirectEmissions", elements=[
            _prop("Scope2_Total_tCO2e","xs:float",s2['scope2_tco2e'],"Scope 2 Total","Grid+Generator+HVAC","tCO2e"),
            _prop("Scope2_Grid_kWh",   "xs:float",s2['grid_kwh'],"Grid Electricity","kWh"),
            _prop("Scope2_Gen_kWh",    "xs:float",s2['generator_kwh'],"Generator","kWh"),
            _prop("Scope2_HVAC_kWh",   "xs:float",s2['hvac_kwh'],"HVAC Energy","kWh"),
            _prop("Scope2_EF_Grid",    "xs:float",s2['ef_grid'],"Grid EF","IEA 2023","kgCO2e/kWh"),
            _prop("Scope2_Standard",   "xs:string",s2['standard'],"Standard"),
        ]),
        _col("CombinedKPIs", elements=[
            _prop("Total_tCO2e",        "xs:float",kpis['total_tco2e'],"Total Emissions","Scope1+Scope2","tCO2e"),
            _prop("EmissionIntensity",  "xs:float",kpis['emission_intensity_kg_per_pcs'],"Emission Intensity","kgCO2e/unit","kgCO2e/pcs"),
            _prop("Scope1_Share_Pct",   "xs:float",kpis['scope1_share_pct'],"Scope 1 Share","%"),
            _prop("Scope2_Share_Pct",   "xs:float",kpis['scope2_share_pct'],"Scope 2 Share","%"),
            _prop("TotalProduction_pcs","xs:int",  kpis['total_production_pcs'],"Total Production","pcs"),
        ]),
    ])

def energy_submodel(machine_id, res):
    sm_id = f"urn:industry40:submodel:machine{machine_id}:energy-profile"
    ep = res['energy_profile']
    return _submodel(sm_id,"EnergyProfile","Machine energy consumption and profile",[
        _prop("PowerRating_kW",   "xs:float",ep['power_rating_kw'],"Rated Power","kW"),
        _prop("IdlePower_kW",     "xs:float",ep['idle_power_kw'],"Idle Power","kW"),
        _prop("OperatingHours",   "xs:float",ep['operating_hours'],"Operating Hours","hours/day"),
        _prop("IdleHours",        "xs:float",ep['idle_hours'],"Idle Hours","hours/day"),
        _prop("ExpectedEnergy_kWh","xs:float",ep['expected_kwh'],"Expected Energy","(Pi×tc)+(Pu×tidle)","kWh"),
        _prop("MeasuredEnergy_kWh","xs:float",ep['measured_kwh'],"Measured Energy","kWh"),
        _prop("EnergyDeviation_Pct","xs:float",ep['deviation_pct'],"Deviation","Measured vs Expected","%"),
        _prop("AvgLoad_kW",       "xs:float",ep['avg_load_kw'],"Avg Load","kW"),
        _prop("MaxLoad_kW",       "xs:float",ep['max_load_kw'],"Peak Load","kW"),
        _prop("OEE_Pct",          "xs:float",ep['oee_pct'],"OEE","%"),
    ])

def lca_submodel(machine_id, lca):
    sm_id = f"urn:industry40:submodel:machine{machine_id}:lifecycle-assessment"
    return _submodel(sm_id,"LifecycleAssessment","ISO 14040/14044 LCA — full machine lifetime",[
        _col("EmbodiedCarbon", elements=[
            _prop("Embodied_kg_CO2e","xs:float",lca['embodied']['embodied_kg_co2e'],"Embodied Carbon","Manufacturing","kgCO2e"),
        ]),
        _col("OperationalCarbon", elements=[
            _prop("Annual_kg_CO2e","xs:float",lca['operational']['annual_kg_co2e'],"Annual Operational","kgCO2e/year"),
            _prop("Lifetime_kg_CO2e","xs:float",lca['operational']['period_kg_co2e'],"Lifetime Operational","kgCO2e"),
        ]),
        _col("MaintenanceCarbon", elements=[
            _prop("Annual_Maintenance_kg","xs:float",lca['maintenance']['annual_kg_co2e'],"Annual Maintenance","kgCO2e/year"),
        ]),
        _col("DisposalCarbon", elements=[
            _prop("Disposal_kg_CO2e","xs:float",lca['disposal']['disposal_kg_co2e'],"Disposal Carbon","kgCO2e"),
            _prop("Recyclability_Credit_kg","xs:float",lca['disposal']['recyclability_credit_kg'],"Recyclability Credit","kgCO2e"),
            _prop("Net_Disposal_kg","xs:float",lca['disposal']['net_disposal_kg_co2e'],"Net Disposal","kgCO2e"),
            _prop("Recyclability_Pct","xs:float",lca['disposal']['recyclability_pct'],"Recyclability","%"),
        ]),
        _col("LCASummary", elements=[
            _prop("Total_Lifecycle_tCO2e","xs:float",lca['total_lifecycle_tco2e'],"Total LCA","tCO2e"),
            _prop("DominantPhase","xs:string",lca['dominant_phase'],"Dominant Phase"),
            _prop("SustainabilityScore","xs:float",lca['sustainability_score'],"Sustainability Score","/100"),
            _prop("LifetimeYears","xs:int",lca['lifetime_years'],"Machine Lifetime","years"),
        ]),
    ])

def ai_submodel(machine_id, forecast, anomaly, maintenance):
    sm_id = f"urn:industry40:submodel:machine{machine_id}:ai-prediction"
    return _submodel(sm_id,"AI_Prediction","AI/ML analytics — forecasting, anomaly detection, maintenance",[
        _col("EmissionForecast", elements=[
            _prop("Trend",        "xs:string",forecast['trend'],"Emission Trend"),
            _prop("SlopePerDay",  "xs:float", forecast['slope_per_day'],"Daily Slope","kgCO2e/day"),
            _prop("R2_Score",     "xs:float", forecast['r2_score'],"Model R²"),
        ]),
        _col("AnomalyDetection", elements=[
            _prop("AnomalyCount",  "xs:int",   anomaly['anomaly_count_zscore'],"Anomalies Detected"),
            _prop("AnomalyRate",   "xs:float", anomaly['anomaly_rate_pct'],"Anomaly Rate","%"),
            _prop("HealthStatus",  "xs:string",anomaly['health_status'],"Health Status"),
        ]),
        _col("PredictiveMaintenance", elements=[
            _prop("MaintenanceRisk","xs:string",maintenance['maintenance_risk'],"Risk Level"),
            _prop("VarianceTrend",  "xs:string",maintenance['variance_trend'],"Load Variance Trend"),
            _prop("Recommendation", "xs:string",maintenance['recommendation'],"Action"),
        ]),
    ])

# ── Factory-level AAS ─────────────────────────────────────────────────────────

def factory_carbon_submodel(factory):
    return _submodel("urn:industry40:submodel:factory:carbon","Factory_Carbon_Submodel",
                     "Factory-wide aggregated Scope 1 + Scope 2 emissions",[
        _prop("Factory_Scope1_tCO2e","xs:float",factory['scope1_tco2e'],"Factory Scope 1","tCO2e"),
        _prop("Factory_Scope2_tCO2e","xs:float",factory['scope2_tco2e'],"Factory Scope 2","tCO2e"),
        _prop("Factory_Total_tCO2e", "xs:float",factory['total_tco2e'], "Factory Total","tCO2e"),
        _prop("Factory_Production_pcs","xs:int", factory['total_production_pcs'],"Total Production","pcs"),
        _prop("Factory_Intensity",    "xs:float",factory['avg_intensity'],"Avg Intensity","kgCO2e/pcs"),
        _prop("Scope1_Share_Pct",     "xs:float",factory['scope1_pct'],"Scope 1 Share","%"),
        _prop("Scope2_Share_Pct",     "xs:float",factory['scope2_pct'],"Scope 2 Share","%"),
    ])

def build_full_aas_environment(machine_results, lca_results, ai_results, factory):
    """Build the complete AAS environment JSON for BaSyx upload."""
    shells, submodels = [], []

    # Machine AAS shells
    for m_id in [1,2,3]:
        res   = machine_results[m_id]
        lca   = lca_results[m_id]
        ai    = ai_results[m_id]
        spec  = __import__('backend.etl.loader', fromlist=['MACHINE_SPECS']).MACHINE_SPECS[m_id]

        sms = [
            nameplate_submodel(m_id, spec),
            carbon_submodel(m_id, res),
            energy_submodel(m_id, res),
            lca_submodel(m_id, lca),
            ai_submodel(m_id, ai['forecast'], ai['anomaly'], ai['maintenance']),
        ]
        submodels.extend(sms)
        shells.append({
            "modelType": "AssetAdministrationShell",
            "id": f"urn:industry40:aas:machine{m_id}",
            "idShort": f"Machine_{m_id}_AAS",
            "description": [{"language":"en","text":f"Digital Twin — Machine {m_id}"}],
            "administration": {"version":"1","revision":"0"},
            "assetInformation": {"assetKind":"Instance","globalAssetId":f"urn:industry40:asset:machine{m_id}"},
            "submodels": [{"type":"ModelReference","keys":[{"type":"Submodel","value":sm["id"]}]} for sm in sms],
        })

    # Factory AAS
    fac_sm = factory_carbon_submodel({
        'scope1_tco2e': round(factory['scope1_kg_co2e']*0.001,6),
        'scope2_tco2e': round(factory['scope2_kg_co2e']*0.001,6),
        'total_tco2e':  round(factory['total_kg_co2e']*0.001,6),
        'total_production_pcs': factory['total_production_pcs'],
        'avg_intensity': factory['avg_intensity'],
        'scope1_pct': factory['scope1_pct'],
        'scope2_pct': factory['scope2_pct'],
    })
    submodels.append(fac_sm)
    shells.append({
        "modelType": "AssetAdministrationShell",
        "id": "urn:industry40:aas:factory",
        "idShort": "Factory_AAS",
        "description": [{"language":"en","text":"Factory-level Carbon Digital Twin"}],
        "administration": {"version":"1","revision":"0"},
        "assetInformation": {"assetKind":"Instance","globalAssetId":"urn:industry40:asset:factory"},
        "submodels": [{"type":"ModelReference","keys":[{"type":"Submodel","value":fac_sm["id"]}]}],
    })

    return {"assetAdministrationShells": shells, "submodels": submodels, "conceptDescriptions": []}

def save_aas_json(env, filepath):
    with open(filepath,'w',encoding='utf-8') as f:
        json.dump(env, f, indent=2, ensure_ascii=False)
    print(f"[AAS] Saved: {filepath}")
