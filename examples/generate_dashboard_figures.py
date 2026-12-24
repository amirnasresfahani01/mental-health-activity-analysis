"""Regenerate the published dashboard figures and metric evidence from the synthetic fixtures."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import precision_recall_curve, roc_curve

from src.dashboard_data import build_demo, overview
from src.dashboard_figures import COHORT_COLORS, METRIC_LABELS, MODEL_COLORS, MUTED
from src.dashboard_ml import NAMES, evaluate
from src.dashboard_ml_panel import uncertainty_rows
from src.dashboard_robustness import coverage_sweep
from src.dashboard_statistics import bootstrap_fixture, compare

DOCS = Path(__file__).resolve().parents[1] / "docs"
STYLE = {"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
         "axes.titlelocation": "left", "axes.titleweight": "bold", "axes.titlesize": 11,
         "legend.frameon": False, "svg.hashsalt": "dashboard"}


def evidence(labels, results, rows):
    teaching = compare(bootstrap_fixture())
    return {
        "data": "synthetic fixtures only",
        "wearable_cohort": overview(build_demo()),
        "teaching_contrast": {"difference": teaching.difference, "hedges_g": teaching.hedges_g,
                              "interval": list(teaching.interval), "replicates": teaching.replicates},
        "ml_benchmark": {
            "artificial_ids": len(labels), "folds": 5, "bootstrap_replicates": 1000,
            "metrics": [{"model": r["Model"], "metric": r["Metric"], "estimate": r["Estimate"],
                         "lower": r["Lower 95%"], "upper": r["Upper 95%"]} for r in rows],
            "importance": {name: dict(zip(NAMES, map(float, r["importance"]))) for name, r in results.items()},
        },
    }


def statistics_figure():
    rows = bootstrap_fixture()
    result = compare(rows)
    sweep = coverage_sweep([(v.identifier, v.cohort, v.mean_activity, v.coverage) for v in build_demo()])
    fig, axes = plt.subplots(1, 3, figsize=(13, 3.8), layout="constrained")
    for position, (cohort, color) in enumerate(COHORT_COLORS.items()):
        values = [v for _, c, v in rows if c == cohort]
        axes[0].scatter(values, [position] * len(values), color=color, alpha=.6, s=36)
        axes[0].scatter(result.means[position], position, marker="D", s=80, color=color, edgecolor="black", zorder=3)
    axes[0].set(yticks=[0, 1], yticklabels=list(COHORT_COLORS), ylim=(-.5, 1.5), xlabel="Artificial value",
                title="Teaching fixture (diamond: mean)")
    lo, hi = result.interval
    axes[1].hlines(0, lo, hi, color="#257de0", linewidth=2)
    axes[1].scatter(result.difference, 0, color="#257de0", s=70, zorder=3)
    axes[1].axvline(0, linestyle="--", color=MUTED, linewidth=1.2)
    axes[1].text(result.difference, .06, f"{result.difference:.2f} [{lo:.2f}, {hi:.2f}]", ha="center")
    axes[1].set(yticks=[], ylim=(-.3, .3), xlabel="Mean difference, B minus A", title="Its 95% bootstrap interval")
    axes[2].plot([100 * r.threshold for r in sweep], [r.difference for r in sweep], marker="o", color="#257de0")
    axes[2].set(ylim=(0, 5), xlabel="Minimum scheduled coverage (%)", ylabel="B minus A",
                title="Wearable cohort: coverage sensitivity")
    return fig


def model_figure(labels, results, rows):
    fig, axes = plt.subplots(2, 2, figsize=(11, 8), layout="constrained")
    markers = dict(zip(MODEL_COLORS, "oD"))
    for name, result in results.items():
        color = MODEL_COLORS[name]
        fpr, tpr, _ = roc_curve(labels, result["probabilities"])
        precision, recall, _ = precision_recall_curve(labels, result["probabilities"])
        axes[0, 0].plot(fpr, tpr, color=color, label=f"{name} ({result['auc']:.3f})")
        axes[0, 1].step(recall, precision, where="post", color=color, label=f"{name} ({result['ap']:.3f})")
        axes[1, 0].plot(result["importance"], NAMES, markers[name], color=color, label=name, markersize=8)
    axes[0, 0].plot([0, 1], [0, 1], "--", color=MUTED, linewidth=1.2, label="Chance")
    axes[0, 0].set(xlabel="False positive rate", ylabel="True positive rate", title="ROC curve (AUC)")
    axes[0, 1].axhline(labels.mean(), linestyle="--", color=MUTED, linewidth=1.2, label="Prevalence")
    axes[0, 1].set(xlabel="Recall", ylabel="Precision", ylim=(0, 1.02), title="Precision–recall curve (average precision)")
    axes[1, 0].axvline(0, linestyle="--", color=MUTED, linewidth=1.2)
    axes[1, 0].set(xlabel="Mean ROC AUC decrease", title="Held-out permutation importance")
    offsets = dict(zip(MODEL_COLORS, (-.12, .12)))
    for row in rows:
        y = list(METRIC_LABELS).index(row["Metric"]) + offsets[row["Model"]]
        axes[1, 1].hlines(y, row["Lower 95%"], row["Upper 95%"], color=MODEL_COLORS[row["Model"]], linewidth=2)
        axes[1, 1].plot(row["Estimate"], y, markers[row["Model"]], color=MODEL_COLORS[row["Model"]], markersize=8)
    axes[1, 1].set(yticks=range(3), yticklabels=list(METRIC_LABELS.values()), xlim=(0, 1), xlabel="Metric value",
                   title="95% intervals, fixed predictions")
    axes[1, 1].invert_yaxis()
    for ax in (axes[0, 0], axes[0, 1], axes[1, 0]):
        ax.legend(fontsize=9)
    fig.suptitle("Synthetic benchmark: 120 artificial rows, five stratified folds", x=.01, ha="left")
    return fig


def main():
    labels, results = evaluate()
    rows = uncertainty_rows(labels, results)
    with plt.rc_context(STYLE):
        for name, figure in (("dashboard-statistics", statistics_figure()),
                             ("dashboard-models", model_figure(labels, results, rows))):
            figure.savefig(DOCS / "assets" / f"{name}.png", dpi=150, metadata={"Software": None})
            plt.close(figure)
    text = json.dumps(evidence(labels, results, rows), indent=2, allow_nan=False) + "\n"
    (DOCS / "verified-dashboard-benchmark.json").write_text(text, encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    main()
