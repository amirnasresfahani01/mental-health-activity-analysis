"""Synthetic research dashboard.

Run from the repository root with the locked dashboard group:
    uv run --no-sync python -m streamlit run src/dashboard_app.py
"""
import streamlit as st
from sklearn.metrics import precision_recall_curve, roc_curve

from src import dashboard_figures as figures
from src.dashboard_data import COHORTS, build_demo, overview, select_views
from src.dashboard_features import FEATURES, build_feature_demo, describe_features
from src.dashboard_ml import NAMES, evaluate
from src.dashboard_ml_panel import uncertainty_rows
from src.dashboard_robustness import coverage_sweep, leave_one_out, outlier_stress
from src.dashboard_statistics import bootstrap_fixture, compare

LABELS = {field: label for field, label, _ in FEATURES}


@st.cache_data(show_spinner="Generating the synthetic cohort")
def demo():
    return build_demo()


@st.cache_data(show_spinner="Extracting features and checking them against the reference extractor")
def feature_demo():
    return build_feature_demo()


@st.cache_data(show_spinner="Cross-validating the synthetic models")
def ml_demo():
    labels, results = evaluate()
    return labels, results, uncertainty_rows(labels, results)


def number(value, pattern="{:.2f}"):
    return "N/A" if value is None else pattern.format(value)


def show(figure):
    st.plotly_chart(figure, width="stretch")


def overview_tab(views):
    kpi = overview(views)
    for column, (label, value, note) in zip(st.columns(4), (
            ("Participants", kpi["participants"], "Fabricated recordings that match the sidebar filters."),
            ("With a complete day", kpi["eligible"], "At least one day with all 1,440 minutes observed."),
            ("Observed / scheduled", number(kpi["coverage"], "{:.1%}"), "Share of all scheduled minutes, including absent days."),
            ("Mean activity", number(kpi["mean_activity"]), "Complete days only; every eligible participant has equal weight."))):
        column.metric(label, value, help=note, border=True)
    left, right = st.columns(2)
    with left:
        show(figures.profile_figure(views))
        st.caption("Uses observed minutes, including incomplete days, so it is a different quantity from the mean activity tile. "
                   "The daytime gap between cohorts was built into the generator.")
    with right:
        show(figures.cohort_coverage_figure(views))
        st.caption("Missing blocks were inserted on purpose. SYN-012 loses one hour every day, so it never has a complete day.")


def participant_tab(views):
    selected = st.selectbox("Synthetic participant", [v.identifier for v in views])
    view = next(v for v in views if v.identifier == selected)
    result = feature_demo()[selected]
    if result.complete_days != view.complete_days:
        raise RuntimeError("Feature and overview coverage disagree")
    a, b, c, d = st.columns(4)
    a.metric("Cohort", view.cohort, border=True)
    b.metric("Complete days", view.complete_days, border=True)
    c.metric("Longest complete run", f"{result.contiguous_complete_days} days", border=True)
    d.metric("Missing minutes", f"{view.expected_minutes - view.observed_minutes:,}", border=True)
    show(figures.activity_figure(view))
    st.caption("Gaps are hours without observations. An observed zero is a value, not a gap, and does not mean sleep.")
    left, right = st.columns(2)
    with left:
        show(figures.coverage_figure(view))
    with right:
        st.markdown("**Rest–activity and temporal features**")
        st.dataframe([{"Feature": x.label, "Value": x.value, "Status": x.status} for x in describe_features(result)],
                     hide_index=True, width="stretch")
        st.caption("M10 and L5 use all complete days. Stability and autocorrelation need two contiguous complete days; "
                   "the spectrum needs three. Gaps are never bridged.")


def contrast_tab(views):
    feature = st.selectbox("Feature", list(LABELS), format_func=LABELS.get, key="contrast_feature")
    rows = [(v.identifier, v.cohort, getattr(feature_demo()[v.identifier], feature)) for v in views]
    contrast = compare(rows)
    a, b, c = st.columns(3)
    a.metric("Difference, B minus A", number(contrast.difference, "{:.4g}"), border=True)
    b.metric("Hedges' g", number(contrast.hedges_g), border=True)
    c.metric("Included, A / B", f"{contrast.counts[0][1]} / {contrast.counts[1][1]}", border=True,
             help="Participants with a defined value for this feature.")
    if any(count[1] for count in contrast.counts):
        show(figures.feature_figure(rows, LABELS[feature]))
    st.info(contrast.reason)
    st.caption("Exploratory and unadjusted. Any difference comes from the generator, not from people.")
    st.subheader("How an interval looks with enough participants")
    teaching = compare(bootstrap_fixture())
    show(figures.interval_figure(teaching, "Teaching fixture: 95% participant bootstrap interval"))
    st.caption(f"A separate fixture with 20 fabricated values per group and {teaching.replicates:,} resamples. "
               "It is unrelated to the wearable cohort above.")


def robustness_tab():
    st.caption("These checks always use the full synthetic cohort and ignore the sidebar filters.")
    feature = st.selectbox("Feature", list(LABELS), format_func=LABELS.get, key="robust_feature")
    rows = [(v.identifier, v.cohort, getattr(feature_demo()[v.identifier], feature), v.coverage) for v in demo()]
    plain = [row[:3] for row in rows]
    sweep = coverage_sweep(rows)
    influence = leave_one_out(plain)
    left, right = st.columns(2)
    with left:
        show(figures.sensitivity_figure(sweep))
        st.dataframe([{"Minimum coverage": f"{r.threshold:.0%}", "A kept": f"{r.counts[0][1]} of {r.counts[0][0]}",
                       "B kept": f"{r.counts[1][1]} of {r.counts[1][0]}", "B minus A": r.difference,
                       "Change": r.delta} for r in sweep], hide_index=True, width="stretch")
    with right:
        show(figures.influence_figure(influence, compare(plain).difference))
        st.caption("A stable contrast does not prove that there is no selection bias. Coverage balance is not demographic fairness.")
    if feature == "mean_activity":
        stressed, _ = outlier_stress(plain)
        with st.expander("Stress test: multiply one participant's mean by five"):
            st.dataframe([{"Perturbed participant": i, "B minus A": d} for i, d in stressed],
                         hide_index=True, width="stretch")
            st.caption("An artificial perturbation, not a realistic device error model.")


def model_tab():
    labels, results, intervals = ml_demo()
    st.info("This benchmark uses its own fixture of 120 artificial rows. It does not use the wearable cohort in the other tabs.")
    show(figures.metric_interval_figure(intervals))
    st.caption("Higher is better for ROC AUC and average precision; lower is better for the Brier score. "
               "1,000 stratified resamples of fixed out-of-fold predictions. The intervals leave out retraining and "
               "external-validation uncertainty, and they overlap, so no model is claimed to be better.")
    curves = {}
    for name, result in results.items():
        fpr, tpr, _ = roc_curve(labels, result["probabilities"])
        precision, recall, _ = precision_recall_curve(labels, result["probabilities"])
        curves[name] = (fpr, tpr, recall, precision)
    for column, figure in zip(st.columns(2), figures.curve_figures(curves, labels.mean())):
        with column:
            show(figure)
    show(figures.importance_figure(results, NAMES))
    st.caption("Measured on held-out folds. The generator gives “noise” no signal, so its importance should sit near zero.")
    with st.expander("Metric table"):
        st.dataframe([dict(row, Metric=figures.METRIC_LABELS[row["Metric"]]) for row in intervals],
                     hide_index=True, width="stretch")


def methods_tab():
    st.markdown("""
#### What this dashboard shows
A tested pipeline for minute-level activity recordings: validation, participant-level features, group contrasts,
robustness checks and leakage-safe model evaluation. Every number comes from a fixed random seed.

#### Methods
- **Unit of analysis.** The participant, not the minute. Minutes from one person are not independent.
- **Coverage.** Measured against the full schedule, so absent days count as missing.
- **Feature parity.** The fast single-pass extractor must match the reference extractor on every field before a value is shown.
- **Intervals.** Percentile bootstrap over participants. No interval is shown with fewer than 10 eligible participants per group.
- **Models.** Five stratified folds, one row per artificial ID. Imputation and scaling are fitted on training folds only. No tuning.

#### Limits
- All data are fabricated. Differences between cohorts were programmed in and say nothing about people.
- Missingness is a fixed pattern, not a model of real device wear.
- Nothing here supports diagnosis, screening, sleep scoring or causal claims.
- The models have no external validation, calibration assessment or fairness assessment.
""")


def main():
    st.set_page_config(page_title="Wearable Activity Research Lab", layout="wide")
    st.title("Wearable Activity Research Lab")
    st.markdown("Participant-level analysis of minute-by-minute activity, from data quality to model evaluation.")
    st.warning("**Synthetic data only.** Every recording is fabricated. Nothing here is medical evidence or a diagnosis.")
    st.sidebar.header("Cohort filters")
    cohort = st.sidebar.selectbox("Synthetic cohort", ("All", *COHORTS))
    minimum = st.sidebar.slider("Minimum scheduled coverage (%)", 0, 100, 0)
    st.sidebar.caption("Filters apply to Overview, Participant and Group contrast.")
    views = select_views(demo(), cohort, minimum / 100)
    tabs = st.tabs(["Overview", "Participant", "Group contrast", "Robustness", "Model benchmark", "Methods and limits"])
    for tab, render in zip(tabs[:3], (overview_tab, participant_tab, contrast_tab)):
        with tab:
            if views:
                render(views)
            else:
                st.info("No synthetic participants meet these filters. Lower the minimum coverage.")
    for tab, render in zip(tabs[3:], (robustness_tab, model_tab, methods_tab)):
        with tab:
            render()


main()
