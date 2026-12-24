"""Presentation adapter for synthetic fixed-OOF uncertainty."""
from src.dashboard_ml_uncertainty import intervals

def uncertainty_rows(y, results, replicates=1000):
    rows = []
    for name, result in results.items():
        estimates = intervals(y, result['probabilities'], replicates=replicates)
        for metric, item in estimates.items():
            lo, hi = item['interval']
            rows.append({'Model': name, 'Metric': metric, 'Estimate': item['estimate'], 'Lower 95%': lo, 'Upper 95%': hi})
    return rows
