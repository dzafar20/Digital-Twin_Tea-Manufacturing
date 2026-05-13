"""
AI/ML Analytics Module
- Emission forecasting (linear regression)
- Anomaly detection (z-score + IQR)
- Sustainability optimization suggestions
- Predictive maintenance indicators
- Comparative analytics
"""
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler

def forecast_emissions(daily_values: list, forecast_days: int = 5) -> dict:
    """
    Linear regression emission forecast.
    Input: list of daily emission values.
    Returns next N days forecast.
    """
    if len(daily_values) < 2:
        return {'forecast': daily_values, 'trend': 'insufficient_data', 'r2': 0}

    X = np.arange(len(daily_values)).reshape(-1,1)
    y = np.array(daily_values)
    model = LinearRegression()
    model.fit(X, y)
    r2 = model.score(X, y)

    future_X = np.arange(len(daily_values), len(daily_values) + forecast_days).reshape(-1,1)
    forecast  = model.predict(future_X).tolist()
    trend = 'increasing' if model.coef_[0] > 0.001 else ('decreasing' if model.coef_[0] < -0.001 else 'stable')

    return {
        'historical':    [round(v,4) for v in daily_values],
        'forecast':      [round(v,4) for v in forecast],
        'trend':         trend,
        'slope_per_day': round(float(model.coef_[0]), 6),
        'r2_score':      round(float(r2), 4),
        'forecast_days': forecast_days,
    }

def detect_anomalies(ts: pd.DataFrame, col: str = 'total_load', threshold: float = 2.5) -> dict:
    """
    Z-score anomaly detection on time-series load data.
    Returns anomalous rows and summary statistics.
    """
    values = ts[col].dropna()
    mean   = float(values.mean())
    std    = float(values.std())
    z_scores = ((values - mean) / std).abs()
    anomaly_mask = z_scores > threshold
    anomaly_count = int(anomaly_mask.sum())

    # IQR method
    q1, q3 = values.quantile(0.25), values.quantile(0.75)
    iqr = q3 - q1
    lower, upper = q1 - 1.5*iqr, q3 + 1.5*iqr
    iqr_anomalies = int(((values < lower) | (values > upper)).sum())

    return {
        'column':          col,
        'mean':            round(mean, 3),
        'std':             round(std, 3),
        'threshold_sigma': threshold,
        'anomaly_count_zscore': anomaly_count,
        'anomaly_count_iqr':    iqr_anomalies,
        'anomaly_rate_pct':     round(anomaly_count / len(values) * 100, 1),
        'lower_bound':     round(float(lower), 3),
        'upper_bound':     round(float(upper), 3),
        'health_status':   'warning' if anomaly_count > 3 else 'normal',
    }

def optimization_insights(machine_results: dict) -> list:
    """
    Rule-based sustainability optimization recommendations.
    Returns prioritized list of insights.
    """
    insights = []
    for m_id, res in machine_results.items():
        s2_pct = res['scope2']['scope2_kg_co2e'] / res['kpis']['total_kg_co2e'] * 100
        if s2_pct > 60:
            insights.append({
                'machine':   m_id,
                'priority':  'HIGH',
                'category':  'Energy Source',
                'insight':   f'Machine {m_id}: {s2_pct:.0f}% of emissions from electricity. Switch to renewable source could reduce by ~{s2_pct*0.82:.0f}%.',
                'potential_reduction_pct': round(s2_pct * 0.82, 1),
            })
        dev = res['energy_profile']['deviation_pct']
        if abs(dev) > 10:
            insights.append({
                'machine':   m_id,
                'priority':  'MEDIUM',
                'category':  'Energy Efficiency',
                'insight':   f'Machine {m_id}: measured energy deviates {dev:+.1f}% from rated spec. Investigate for energy waste or sensor drift.',
                'potential_reduction_pct': abs(dev) * 0.3,
            })
        oee = res['energy_profile']['oee_pct']
        if oee < 95:
            insights.append({
                'machine':   m_id,
                'priority':  'MEDIUM',
                'category':  'Production Efficiency',
                'insight':   f'Machine {m_id}: OEE at {oee}%. Each +1% OEE improves emission intensity by ~1%.',
                'potential_reduction_pct': round((95 - oee) * 0.8, 1),
            })
        insights.append({
            'machine':  m_id,
            'priority': 'HIGH',
            'category': 'Fuel',
            'insight':  f'Machine {m_id}: Diesel combustion = {res["scope1"]["scope1_kg_co2e"]:.0f} kg CO₂e/day. Consider electrification or HVO fuel.',
            'potential_reduction_pct': 70.0,
        })
    insights.sort(key=lambda x: {'HIGH':0,'MEDIUM':1,'LOW':2}[x['priority']])
    return insights

def comparative_analytics(machine_results: dict) -> dict:
    """Cross-machine comparative analysis."""
    machines = list(machine_results.keys())
    intensities = {m: machine_results[m]['kpis']['emission_intensity_kg_per_pcs'] for m in machines}
    best_m  = min(intensities, key=intensities.get)
    worst_m = max(intensities, key=intensities.get)
    best_i  = intensities[best_m]
    worst_i = intensities[worst_m]
    improvement_potential = (worst_i - best_i) / worst_i * 100 if worst_i > 0 else 0
    return {
        'emission_intensities':       {str(m): round(v,6) for m,v in intensities.items()},
        'best_machine':               best_m,
        'worst_machine':              worst_m,
        'best_intensity':             round(best_i, 6),
        'worst_intensity':            round(worst_i, 6),
        'improvement_potential_pct':  round(improvement_potential, 1),
        'benchmark_machine':          best_m,
        'sustainability_ranking':     sorted(machines, key=lambda m: intensities[m]),
    }

def predictive_maintenance(ts: pd.DataFrame, machine_id: int) -> dict:
    """
    Simple predictive maintenance signal from load variance trend.
    High and increasing variance → potential bearing/motor wear.
    """
    day1 = ts[ts['day']==1]['total_load']
    day2 = ts[ts['day']==2]['total_load']
    var1 = float(day1.var())
    var2 = float(day2.var())
    trend = 'increasing' if var2 > var1 * 1.1 else ('decreasing' if var2 < var1 * 0.9 else 'stable')
    risk  = 'HIGH' if var2 > 3 else ('MEDIUM' if var2 > 1.5 else 'LOW')
    return {
        'machine_id':      machine_id,
        'day1_load_var':   round(var1, 4),
        'day2_load_var':   round(var2, 4),
        'variance_trend':  trend,
        'maintenance_risk': risk,
        'recommendation':  'Schedule inspection' if risk == 'HIGH' else ('Monitor closely' if risk == 'MEDIUM' else 'Normal operation'),
    }
