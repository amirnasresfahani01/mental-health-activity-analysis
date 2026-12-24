"""Plotly figures for generated synthetic views only."""
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Validated colour-vision-safe pair; colour follows the entity in every chart.
BLUE, ORANGE, MUTED = "#257de0", "#f47230", "#8a8a8a"
COHORT_COLORS = {"Pattern A": BLUE, "Pattern B": ORANGE}
MODEL_COLORS = {"Logistic regression": BLUE, "Random forest": ORANGE}
MODEL_SYMBOLS = {"Logistic regression": "circle", "Random forest": "diamond"}
METRIC_LABELS = {"auc": "ROC AUC", "ap": "Average precision", "brier": "Brier score"}


def _layout(fig, title, height=380, **axes):
    fig.update_layout(title=title, height=height, template="plotly_white",
                      margin=dict(l=10, r=10, t=70, b=10),
                      legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0, title=None),
                      **axes)
    fig.update_xaxes(automargin=True)
    fig.update_yaxes(automargin=True)
    return fig


def activity_figure(view):
    x, y, counts = zip(*view.hourly)
    fig = go.Figure(go.Scatter(x=x, y=y, customdata=counts, mode="lines+markers",
                              line=dict(color=COHORT_COLORS[view.cohort], width=2),
                              marker={"size": 3}, connectgaps=False,
                              hovertemplate="%{x}<br>Observed mean: %{y:.2f}<br>Minutes: %{customdata}/60<extra></extra>"))
    fig.update_yaxes(rangemode="tozero")
    return _layout(fig, f"{view.identifier} | Hourly observed activity",
                   xaxis_title="Synthetic timestamp", yaxis_title="Activity counts (not steps)")


def coverage_figure(view):
    x = [str(d) for d, _, _ in view.daily]
    observed = [n for _, n, _ in view.daily]
    fig = go.Figure([go.Bar(name="Observed", x=x, y=observed, marker_color=BLUE),
                     go.Bar(name="Missing", x=x, y=[1440 - n for n in observed],
                            marker=dict(color="#d9d9d9", pattern=dict(shape="/", fgcolor=MUTED)))])
    fig.update_layout(barmode="stack", bargap=.5)
    fig.update_xaxes(type="category")
    return _layout(fig, f"{view.identifier} | Scheduled recording coverage", 340,
                   xaxis_title="Scheduled day", yaxis_title="Minutes per planned day")


def cohort_coverage_figure(views):
    """Participant by day heatmap; every scheduled day is shown, including absent days."""
    days = [f"Day {i + 1}" for i in range(len(views[0].daily))]
    z = [[100 * n / 1440 for _, n, _ in v.daily] for v in views]
    fig = go.Figure(go.Heatmap(
        x=days, y=[v.identifier for v in views], z=z, zmin=0, zmax=100, xgap=2, ygap=2,
        colorscale=[[0, "#cce3fd"], [.5, "#338ced"], [1, "#0e3d7e"]],
        colorbar=dict(title="Observed %"),
        hovertemplate="%{y}, %{x}<br>Observed: %{z:.1f}% of 1,440 minutes<extra></extra>"))
    fig.update_yaxes(autorange="reversed")
    return _layout(fig, "Scheduled minutes observed per participant and day", 420)


def daily_profile(views):
    """Mean by clock hour: hours within participant first, then equal participant weight."""
    profiles = {}
    for cohort in COHORT_COLORS:
        members = [v for v in views if v.cohort == cohort]
        if not members:
            continue
        hours = []
        for hour in range(24):
            means = []
            for view in members:
                values = [y for _, y, _ in view.hourly[hour::24] if y is not None]
                if values:
                    means.append(sum(values) / len(values))
            hours.append(sum(means) / len(means) if means else None)
        profiles[cohort] = tuple(hours)
    return profiles


def profile_figure(views):
    fig = go.Figure()
    for cohort, values in daily_profile(views).items():
        fig.add_scatter(x=list(range(24)), y=values, name=cohort, mode="lines",
                        line=dict(color=COHORT_COLORS[cohort], width=2),
                        hovertemplate="%{x}:00<br>%{y:.1f}<extra>" + cohort + "</extra>")
    fig.update_layout(hovermode="x unified")
    fig.update_xaxes(dtick=4, range=[0, 23])
    fig.update_yaxes(rangemode="tozero")
    return _layout(fig, "Average day by synthetic cohort", 420, xaxis_title="Clock hour",
                   yaxis_title="Activity counts")


def feature_figure(rows, label):
    """One dot per participant. Undefined values are omitted, never drawn as zero."""
    fig = go.Figure()
    for cohort, color in COHORT_COLORS.items():
        kept = [(i, v) for i, c, v in rows if c == cohort and v is not None]
        if kept:
            fig.add_scatter(x=[v for _, v in kept], y=[cohort] * len(kept), text=[i for i, _ in kept],
                            mode="markers", showlegend=False,
                            marker=dict(size=12, color=color, opacity=.75, line=dict(width=1, color="white")),
                            hovertemplate="%{text}<br>%{x:.4g}<extra></extra>")
    return _layout(fig, f"{label} by participant", 280, xaxis_title=label)


def interval_figure(contrast, title):
    lo, hi = contrast.interval
    fig = go.Figure(go.Scatter(
        x=[contrast.difference], y=["B minus A"], mode="markers", marker=dict(size=12, color=BLUE),
        error_x=dict(type="data", symmetric=False, array=[hi - contrast.difference],
                     arrayminus=[contrast.difference - lo], thickness=2, width=8),
        hovertemplate=f"%{{x:.2f}} [{lo:.2f}, {hi:.2f}]<extra></extra>"))
    fig.add_vline(x=0, line_dash="dash", line_color=MUTED)
    return _layout(fig, title, 240, xaxis_title="Mean difference (arbitrary units)")


def sensitivity_figure(sweep):
    fig = go.Figure(go.Scatter(
        x=[100 * r.threshold for r in sweep], y=[r.difference for r in sweep], mode="lines+markers",
        connectgaps=False, line=dict(color=BLUE, width=2), marker=dict(size=9),
        customdata=[(r.counts[0][1], r.counts[1][1]) for r in sweep],
        hovertemplate="Coverage ≥ %{x:.0f}%<br>B − A: %{y:.4g}<br>Eligible A/B: %{customdata[0]}/%{customdata[1]}<extra></extra>"))
    fig.add_hline(y=0, line_dash="dash", line_color=MUTED)
    return _layout(fig, "Contrast under stricter coverage rules", 340,
                   xaxis_title="Minimum scheduled coverage (%)", yaxis_title="B minus A")


def influence_figure(influence, baseline):
    fig = go.Figure(go.Scatter(
        x=[d for _, d, _ in influence], y=[i for i, _, _ in influence], mode="markers",
        marker=dict(size=10, color=BLUE), hovertemplate="Without %{y}<br>B − A: %{x:.4g}<extra></extra>"))
    if baseline is not None:
        fig.add_vline(x=baseline, line_dash="dash", line_color=MUTED,
                      annotation_text=f"All participants: {baseline:.4g}")
    fig.update_yaxes(autorange="reversed")
    return _layout(fig, "Contrast after leaving one participant out", 380, xaxis_title="B minus A")


def curve_figures(curves, prevalence):
    """curves: model -> (fpr, tpr, recall, precision)."""
    roc, pr = go.Figure(), go.Figure()
    for name, (fpr, tpr, recall, precision) in curves.items():
        line = dict(color=MODEL_COLORS[name], width=2)
        roc.add_scatter(x=fpr, y=tpr, name=name, mode="lines", line=line)
        # Precision is a step function of recall; linear joins would overstate it.
        pr.add_scatter(x=recall, y=precision, name=name, mode="lines", line=dict(line, shape="hv"))
    roc.add_scatter(x=[0, 1], y=[0, 1], name="Chance", mode="lines",
                    line=dict(color=MUTED, dash="dash", width=1.5))
    pr.add_hline(y=prevalence, line_dash="dash", line_color=MUTED,
                 annotation_text=f"Prevalence {prevalence:.2f}", annotation_position="bottom right")
    for fig in (roc, pr):
        fig.update_yaxes(range=[0, 1.02])
        fig.update_xaxes(range=[0, 1.01])
    return (_layout(roc, "ROC curve", 420, xaxis_title="False positive rate", yaxis_title="True positive rate"),
            _layout(pr, "Precision–recall curve", 420, xaxis_title="Recall", yaxis_title="Precision"))


def importance_figure(results, names):
    fig = go.Figure()
    for name, result in results.items():
        fig.add_scatter(x=result["importance"], y=list(names), name=name, mode="markers",
                        marker=dict(size=11, color=MODEL_COLORS[name], symbol=MODEL_SYMBOLS[name]),
                        hovertemplate="%{y}: %{x:.3f}<extra>" + name + "</extra>")
    fig.add_vline(x=0, line_dash="dash", line_color=MUTED)
    return _layout(fig, "Held-out permutation importance", 340, xaxis_title="Mean ROC AUC decrease")


def metric_interval_figure(rows):
    """One panel per metric: the metrics have different directions and scales."""
    fig = make_subplots(cols=3, rows=1, shared_yaxes=True, subplot_titles=list(METRIC_LABELS.values()))
    for row in rows:
        fig.add_scatter(
            x=[row["Estimate"]], y=[row["Model"]], mode="markers", showlegend=False,
            col=list(METRIC_LABELS).index(row["Metric"]) + 1, row=1,
            marker=dict(size=11, color=MODEL_COLORS[row["Model"]], symbol=MODEL_SYMBOLS[row["Model"]]),
            error_x=dict(type="data", symmetric=False, thickness=2, width=6,
                         array=[row["Upper 95%"] - row["Estimate"]],
                         arrayminus=[row["Estimate"] - row["Lower 95%"]]),
            hovertemplate=f"{row['Estimate']:.3f} [{row['Lower 95%']:.3f}, {row['Upper 95%']:.3f}]<extra>{row['Model']}</extra>")
    fig.update_layout(title="95% bootstrap intervals, conditional on fixed predictions", height=250,
                      template="plotly_white", margin=dict(l=10, r=10, t=90, b=10))
    fig.update_yaxes(automargin=True)
    return fig
