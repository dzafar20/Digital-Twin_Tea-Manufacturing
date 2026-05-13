# Carbon Emission Assessment using an Industry 4.0 Digital Twin Framework

> A hierarchical sustainability digital twin for comparative carbon emission
> and lifecycle assessment (LCA) analysis of industrial machines.
> Built on Eclipse BaSyx, Docker, Python, and the GHG Protocol.

---

## Architecture

```
Excel File  →  Python  →  BaSyx  →  Docker  →  AAS  →  HTML Dashboard
```

```
┌──────────────────────────────────────────────────────────────────┐
│                     FACTORY FLOOR DATA                           │
│       Excel — machine specs + timestamped load/production        │
└──────────────────────────┬───────────────────────────────────────┘
                           │  pd.read_excel()
┌──────────────────────────▼───────────────────────────────────────┐
│                      PYTHON BACKEND                              │
│  ETL → Carbon Calc → LCA → AI/ML → AAS Builder → BaSyx Push     │
│  GHG Protocol · IPCC AR6 · IEA 2023 · ISO 14040/14044           │
└──────────────────────────┬───────────────────────────────────────┘
                           │  requests.post() REST API
┌──────────────────────────▼───────────────────────────────────────┐
│                  ECLIPSE BASYX (Docker)                          │
│   AAS Environment · Registry · Port 8081                         │
│   IEC 63278 AAS Part 2 V3 · 4 Shells · 16 Submodels             │
└──────────────────────────┬───────────────────────────────────────┘
                           │
┌──────────────────────────▼───────────────────────────────────────┐
│                    HTML DASHBOARD                                │
│   Industry 4.0 Control Center  +  Interactive Scenario Simulator │
└──────────────────────────────────────────────────────────────────┘
```

---

## Results Summary

| | Machine 1 | Machine 2 | Machine 3 ★ |
|--|-----------|-----------|-------------|
| **Material** | 80% Iron + 20% SS | 80% Iron + 20% SS | 100% SS |
| **Weight** | 1,000 kg | 1,000 kg | 1,000 kg |
| **Scope 1 (daily)** | 536.0 kg CO₂e | 536.0 kg CO₂e | 536.0 kg CO₂e |
| **Scope 2 (daily)** | 346.3 kg CO₂e | 346.3 kg CO₂e | 314.1 kg CO₂e |
| **Total (daily)** | 882.3 kg CO₂e | 882.3 kg CO₂e | 850.1 kg CO₂e |
| **Emission Intensity** | 0.01233 kg/pcs | 0.01557 kg/pcs | **0.00384 kg/pcs** |
| **OEE** | 95% | 95% | 94% |
| **Actual Lifetime** | 21 yr (+6yr) | 18 yr (+3yr) | 7 yr (−8yr) |
| **LCA Total** | 6,772 tCO₂e | 5,809 tCO₂e | 2,180 tCO₂e |
| **Factory Total** | **Scope 1: 1,608 kg · Scope 2: 1,007 kg · Combined: 2,615 kg = 2.615 tCO₂e/day** |

---

## Project Structure

```
carbon-emission-digital-twin/
│
├── README.md                        ← This file
├── requirements.txt                 ← Python dependencies
├── .gitignore
├── main.py                          ← Run this — full pipeline
│
├── backend/
│   ├── etl/
│   │   └── loader.py                ← Reads Excel, parses machine specs + time-series
│   ├── carbon/
│   │   └── calculator.py            ← Scope 1 & 2 calculations (GHG Protocol)
│   ├── lca/
│   │   └── lifecycle.py             ← Lifecycle Assessment (ISO 14040/14044)
│   ├── ai/
│   │   └── analytics.py             ← Forecasting, anomaly detection, optimization
│   ├── aas/
│   │   └── builder.py               ← AAS JSON builder (IEC 63278 V3)
│   ├── api/
│   │   └── basyx_connector.py       ← REST API connector to Eclipse BaSyx
│   └── alerts/
│       └── __init__.py              ← Alert framework (extensible)
│
├── data/
│   ├── excel/                       ← Place your Excel file here
│   │   └── .gitkeep
│   └── output/                      ← Auto-generated (gitignored)
│       ├── industry40_aas.json      ← Full AAS environment
│       └── full_results.json        ← All computed results
│
├── docker/
│   ├── docker-compose.yml           ← BaSyx + PostgreSQL + Dashboard
│   └── README_DOCKER.md
│
├── dashboard/
│   ├── dashboard.html               ← Industry 4.0 control center dashboard
│   └── simulator.html               ← Interactive 3-machine scenario simulator
│
└── docs/
    ├── ARCHITECTURE.md              ← Full system + AAS hierarchy + formulas
    ├── DATA_FORMAT.md               ← Excel column specifications
    └── SCALABILITY.md               ← Prototype → enterprise roadmap
```

---

## Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Add your Excel data
```
data/excel/Carbon_Emission_Data.xlsx
```
See `docs/DATA_FORMAT.md` for column specifications.

### 3. Start BaSyx (Docker)
```bash
docker run -p 8081:8081 -p 3000:3000 \
  eclipsebasyx/aas-environment:2.0.0-milestone-02
```

### 4. Run the pipeline
```bash
python main.py            # full pipeline with BaSyx push
python main.py --no-push  # offline test (no Docker needed)
```

### 5. Open dashboard
Double-click `dashboard/dashboard.html` or `dashboard/simulator.html`

---

## Input Variables — Complete List

All 27 variables used in this assessment, with sources and assumed values clearly marked.

### Variables from Excel File (measured data)

| # | Category | Variable | Unit | M1 | M2 | M3 | Source |
|---|----------|----------|------|-----|-----|-----|--------|
| 1 | Machine | Power Rating (Pi) | kW | 10 | 10 | 4 | Excel — nameplate |
| 2 | Machine | Idle Power (Pu) | kW | 6 | 6 | 2 | Excel — nameplate |
| 3 | Operation | Operating Time (tc) | hrs/day | 18 | 18 | 18 | Excel — shift log |
| 4 | Operation | Idle Time (tidle) | hrs/day | 6 | 6 | 6 | Excel — shift log |
| 5 | Energy | Electricity Consumption | kWh/day | 216 | 216 | 84 | Excel — energy meter |
| 6 | Energy | Fuel Consumption | L/day | 200 | 200 | 200 | Excel — fuel log |
| 7 | Energy | Fuel Type | — | Diesel | Diesel | Diesel | Excel |
| 8 | Energy | HVAC Load | kW | 70 | 70 | 70 | Excel (20 Tons rating) |
| 9 | Energy | Electricity Source | — | 95% Grid + 5% Generator | 95% Grid + 5% Generator | 95% Grid + 5% Generator | Excel |
| 10 | Production | Design Output | pcs/day | 37,800 | 37,800 | 124,200 | Excel |
| 11 | Production | OEE % | % | 95% | 95% | 94% | Excel — 6-month average |
| 12 | Human | Dedicated Resources | persons | 1 Operator + 3 Packers | 1 Operator + 3 Packers | 2 Operators + 1 Helper | Excel |
| 13 | Material | Packaging Type | — | Laminate Reel (PET/MPET/PE) | Laminate Reel (PET/MPET/PE) | Inner Liner + Card Box | Excel |

### Variables Provided by Company (LCA data)

| # | Category | Variable | Unit | M1 | M2 | M3 | Source |
|---|----------|----------|------|-----|-----|-----|--------|
| 14 | LCA | Machine Weight | kg | 1,000 | 1,000 | 1,000 | Company data |
| 15 | LCA | Material — Iron % | % | 80% | 80% | 0% | Company data |
| 16 | LCA | Material — Stainless Steel % | % | 20% | 20% | 100% | Company data |
| 17 | LCA | Design Lifetime | years | 15 | 15 | 15 | Industry standard |
| 18 | LCA | Actual Lifetime | years | 21 (+6yr) | 18 (+3yr) | 7 (−8yr) | Company data |
| 19 | LCA | Spare Parts / Year | parts | 240 / 2,000 | 400 / 2,000 | 80 / 1,200 | Company data |

### Assumed Values (with justification)

| # | Variable | Value | Justification | Standard |
|---|----------|-------|---------------|----------|
| 20 | Average spare part weight | 0.5 kg | Industry average for industrial machinery | Engineering estimate |
| 21 | Non-recyclable waste at disposal | 20% | Conservative estimate for mixed-material machines | ISO 14044 |
| 22 | Diesel emission factor | 2.68 kg CO₂e/L | IPCC AR6 Annex II, Table A.II.1.2 | IPCC AR6 (2021) |
| 23 | Grid electricity emission factor | 0.233 kg CO₂e/kWh | European average grid intensity | IEA 2023 |
| 24 | Diesel generator emission factor | 0.450 kg CO₂e/kWh | On-site generation efficiency penalty | IEA 2023 |
| 25 | Iron embodied carbon | 1.91 kg CO₂e/kg | Basic oxygen furnace route | World Steel Assoc. 2023 |
| 26 | Stainless steel embodied carbon | 6.15 kg CO₂e/kg | Electric arc furnace, average alloy | ISSF 2023 |
| 27 | Steel recycling credit | 1.46 kg CO₂e/kg | Avoided burden — scrap steel credit | Industry average |

---

## Emission Formulas

### Scope 1 — Direct Emissions (fuel combustion)
```
E_scope1 = fuel_liters × EF_fuel

Machine 1: 200L × 2.68 = 536.0 kg CO₂e/day
Machine 2: 200L × 2.68 = 536.0 kg CO₂e/day
Machine 3: 200L × 2.68 = 536.0 kg CO₂e/day
```

### Scope 2 — Indirect Emissions (purchased electricity)
```
E_scope2 = (grid_kWh × EF_grid) + (gen_kWh × EF_gen) + (hvac_kWh × EF_hvac)

Machine 1: (205.2 × 0.233) + (10.8 × 0.450) + (1260 × 0.233) = 346.3 kg CO₂e/day
Machine 2: (205.2 × 0.233) + (10.8 × 0.450) + (1260 × 0.233) = 346.3 kg CO₂e/day
Machine 3:  (79.8 × 0.233) + (4.2  × 0.450) + (1260 × 0.233) = 314.1 kg CO₂e/day
```

### Machine Energy Profile (validation)
```
E_expected = (Pi × tc) + (Pu × t_idle)
Deviation  = (E_measured − E_expected) / E_expected × 100

Machine 1: (10kW × 18h) + (6kW × 6h) = 216 kWh expected ✓
Machine 2: (10kW × 18h) + (6kW × 6h) = 216 kWh expected ✓
Machine 3:  (4kW × 18h) + (2kW × 6h) =  84 kWh expected ✓
```

### Emission Intensity
```
Intensity = total_kg_CO2e / production_pcs

Machine 1: 882.3 / 71,565 = 0.01233 kg CO₂e/pcs
Machine 2: 882.3 / 56,667 = 0.01557 kg CO₂e/pcs  ← worst
Machine 3: 850.1 / 221,518 = 0.00384 kg CO₂e/pcs ← best ★
```

### Lifecycle Assessment (ISO 14040/14044)
```
E_embodied    = (weight_iron × 1.91) + (weight_ss × 6.15)
E_operational = daily_kg_CO2e × 365 × actual_lifetime_years
E_maintenance = spare_parts/yr × 0.5kg × material_EF × years
E_disposal    = max(0, (embodied × 0.20) − (weight × 1.46))
LCA_total     = E_embodied + E_operational + E_maintenance + E_disposal

Machine 1 (21yr): 2,758 + 6,762,462 + 6,950 + 0 = 6,772,170 kg = 6,772 tCO₂e
Machine 2 (18yr): 2,758 + 5,796,396 + 9,929 + 0 = 5,809,083 kg = 5,809 tCO₂e
Machine 3  (7yr): 6,150 + 2,171,911 + 1,722 + 0 = 2,179,783 kg = 2,180 tCO₂e
```

---

## AAS Structure (IEC 63278)

```
Factory_AAS [urn:industry40:aas:factory]
└── Factory_Carbon_Submodel          (scope1, scope2, total, intensity)

Machine_1_AAS [urn:industry40:aas:machine1]
├── Nameplate                        (machine ID, power, OEE, workers, packaging)
├── CarbonEmissions
│   ├── Scope1_DirectEmissions       (total_tCO2e, fuel_liters, EF, standard)
│   ├── Scope2_IndirectEmissions     (total_tCO2e, grid_kWh, gen_kWh, hvac_kWh, EF)
│   └── CombinedKPIs                 (total, intensity, scope shares, production)
├── EnergyProfile                    (rated power, measured, expected, deviation, OEE)
├── LifecycleAssessment
│   ├── EmbodiedCarbon               (material breakdown, kg CO₂e)
│   ├── OperationalCarbon            (annual, design life, actual life)
│   ├── MaintenanceCarbon            (spare parts, EF, annual, total)
│   ├── DisposalCarbon               (credit, waste, net, recyclability %)
│   └── LCASummary                   (total tCO₂e, dominant phase, score)
└── AI_Prediction
    ├── EmissionForecast             (trend, slope, R² score)
    ├── AnomalyDetection             (count, rate, health status)
    └── PredictiveMaintenance        (risk level, variance trend, recommendation)

Machine_2_AAS, Machine_3_AAS — same structure
Total: 4 shells · 16 submodels · 70+ properties
```

---

## Standards & References

| Standard | Application | Reference |
|----------|-------------|-----------|
| GHG Protocol Corporate Standard | Scope 1 & 2 accounting | WRI / WBCSD |
| IPCC AR6 (2021) | Fuel combustion emission factors | Table A.II.1.2 |
| IEA Electricity Factors 2023 | Grid and generator emission factors | IEA OECD |
| ISO 14040 / ISO 14044 | Lifecycle Assessment methodology | ISO |
| IEC 63278 AAS Part 2 V3 | Asset Administration Shell schema | IEC / Plattform I4.0 |
| World Steel Association 2023 | Iron embodied carbon (1.91 kg/kg) | worldsteel.org |
| ISSF 2023 | Stainless steel embodied carbon (6.15 kg/kg) | issf.org |
| Eclipse BaSyx | AAS middleware platform | Fraunhofer IESE |

---

## Docker Services

```bash
cd docker && docker-compose up -d
```

| Service | Port | Purpose |
|---------|------|---------|
| BaSyx AAS Server | 8081 | AAS storage + REST API |
| BaSyx Registry | 8082 | AAS discovery |
| PostgreSQL | 5432 | Persistent storage |
| Dashboard (nginx) | 3000 | Serve HTML files |

Verify at: `http://localhost:8081/submodels` and `http://localhost:8081/shells`

---

## Dashboard Features

### `dashboard/dashboard.html` — Industry 4.0 Control Center
- 6 executive KPI cards
- Scope 1 vs 2 donut chart
- Machine comparison bar charts
- Daily production and load profile
- LCA phase breakdown with interactive M1/M2/M3 tabs
- Complete 27-variable input table with assumed values flagged
- AAS hierarchy visualization with live status
- AI optimization insights (5 recommendations)
- All emission factors and formulas displayed

### `dashboard/simulator.html` — Interactive Scenario Simulator
- 3 fully independent machine panels
- 10 sliders per machine: fuel, electricity, HVAC, hours, production, OEE, lifetime, spare parts
- 2 dropdowns per machine: fuel type, electricity source
- Live recalculation on every input change
- Comparison charts update across all 3 machines simultaneously
- Auto-generated optimization insights per machine
- LCA recalculates live with lifetime and spare parts sliders
- Reset to baseline button per machine

---

## Scalability

See `docs/SCALABILITY.md` for the full roadmap:

| Phase | Change | Effort |
|-------|--------|--------|
| 1.1 — Persistent DB | PostgreSQL backend for BaSyx | 1–2 days |
| 1.2 — Automation | Apache Airflow scheduled pipeline | 3–5 days |
| 1.3 — Live API | FastAPI + WebSocket | 1–2 weeks |
| 2.0 — Live Sensors | OPC-UA / MQTT connectors | 2–4 weeks |
| 2.1 — Cloud | Kubernetes deployment | 2–4 weeks |
| 3.0 — Enterprise | Auth, multi-factory, ERP integration | 2–3 months |

The core calculation engine (carbon formulas, LCA, AAS schema) requires
**no changes** at any scale — only the infrastructure layer changes.

---

## License

MIT License — free to use, modify, and distribute with attribution.

---

## Acknowledgements

- **Eclipse BaSyx** — Open-source AAS middleware (Fraunhofer IESE)
- **GHG Protocol** — Emission accounting standard (WRI / WBCSD)
- **IPCC** — Climate science and emission factors
- **TU Berlin** — Academic supervision and project context
