"""Run from the repository root with Streamlit in a reviewed environment."""
import streamlit as st
from src.dashboard_data import build_demo, select_views, overview, COHORTS
from src.dashboard_figures import activity_figure, coverage_figure

st.set_page_config(page_title='Wearable Activity Research Lab', layout='wide')
st.title('Wearable Activity Research Lab')
st.warning('SYNTHETIC DATA ONLY — fabricated patterns; not medical evidence, diagnosis, sleep or causal inference.')

@st.cache_data(show_spinner=False)
def demo():
    return build_demo()

cohort = st.sidebar.selectbox('Synthetic cohort', ('All', *COHORTS))
minimum = st.sidebar.slider('Minimum planned coverage (%)', 0, 100, 0)
views = select_views(demo(), cohort, minimum/100)
kpi = overview(views)
a,b,c,d = st.columns(4)
a.metric('Participants', kpi['participants'])
b.metric('Complete-day eligible', kpi['eligible'])
c.metric('Observed / planned', 'N/A' if kpi['coverage'] is None else f"{kpi['coverage']:.1%}")
d.metric('Participant-weighted mean', 'N/A' if kpi['mean_activity'] is None else f"{kpi['mean_activity']:.2f}")
st.caption('Mean uses equally weighted participants with ≥1 complete 1,440-minute day; coverage uses all scheduled minutes. Filters change the selected synthetic cohort.')
if not views:
    st.info('No synthetic participants meet these filters.')
    st.stop()
selected = st.selectbox('Synthetic participant', [v.identifier for v in views])
view = next(v for v in views if v.identifier == selected)
activity, quality, methods = st.tabs(['Activity timeline', 'Data quality', 'Methods & limitations'])
with activity:
    st.plotly_chart(activity_figure(view), width="stretch")
    st.caption('Hourly means use observed minutes only, including incomplete days. Empty hours are gaps; observed zero is a value.')
with quality:
    st.plotly_chart(coverage_figure(view), width="stretch")
    st.metric('Complete days', view.complete_days)
    st.metric('Missing minutes', view.expected_minutes-view.observed_minutes)
with methods:
    st.markdown('Fixed artificial cohort and seed. No upload, external data connector, human record, or model prediction. Naive synthetic timestamps; real device clock, wear status and missingness mechanisms are unknown. No sleep inference.')

# Phase 2: independent feature eligibility, no gap filling.
from src.dashboard_features import build_feature_demo, describe_features, FEATURES

@st.cache_data(show_spinner=False)
def feature_demo():
    return build_feature_demo()

st.header('Rest–activity and temporal features')
result = feature_demo()[selected]
if result.complete_days != view.complete_days:
    raise RuntimeError('Feature and overview coverage disagree')
st.caption(f'Complete days: {result.complete_days}; longest contiguous run: {result.contiguous_complete_days}.')
st.dataframe([{'Feature': c.label, 'Value': c.value, 'Status': c.status}
              for c in describe_features(result)], hide_index=True)
st.caption('M10/L5 use all complete days. Stability and ACF require two contiguous days; FFT requires three. No gap bridging. Clock-time patterns are not sleep or clinical measurements.')

# Phase 3: separate actual demo cohort and teaching-only resampling fixture.
from src.dashboard_statistics import compare, bootstrap_fixture
import plotly.graph_objects as go
st.header('Exploratory participant contrasts')
feature = st.selectbox('Contrast feature', [f[0] for f in FEATURES])
rows = [(v.identifier, v.cohort, getattr(feature_demo()[v.identifier], feature)) for v in views]
contrast = compare(rows)
st.write({'Pattern A (received, included, excluded)': contrast.counts[0], 'Pattern B (received, included, excluded)': contrast.counts[1], 'B minus A': contrast.difference, 'Hedges g': contrast.hedges_g})
st.caption(contrast.reason)
st.caption('Exploratory unadjusted contrasts, not clinical or causal evidence. Cohort filters may remove one group.')
with st.expander('Separate synthetic bootstrap teaching example'):
    teaching = compare(bootstrap_fixture())
    lo, hi = teaching.interval
    fig = go.Figure(go.Scatter(x=[teaching.difference], y=['B minus A'], mode='markers', error_x=dict(type='data', symmetric=False, array=[hi-teaching.difference], arrayminus=[teaching.difference-lo])))
    fig.add_vline(x=0, line_dash='dash')
    fig.update_layout(title='Artificial teaching fixture: 95% percentile interval', xaxis_title='Mean difference (arbitrary units)')
    st.plotly_chart(fig, width="stretch")
    st.caption('20 fabricated values per group; independent of the wearable demo. 2,000 resamples, seed 2026. Not an empirical finding.')

# Phase 4: keep all original synthetic participants in coverage denominators.
from src.dashboard_robustness import coverage_sweep, leave_one_out, outlier_stress
st.header('Sensitivity and coverage imbalance')
st.caption('Fixed full synthetic cohort; independent of sidebar filters. Coverage imbalance is not demographic fairness.')
robust_rows = [(v.identifier, v.cohort, getattr(feature_demo()[v.identifier], feature), v.coverage) for v in demo()]
sweep = coverage_sweep(robust_rows)
st.dataframe([{'Minimum coverage': r.threshold, 'A eligible': r.counts[0][1], 'A received': r.counts[0][0], 'B eligible': r.counts[1][1], 'B received': r.counts[1][0], 'B minus A': r.difference, 'Change from baseline': r.delta} for r in sweep], hide_index=True)
fig = go.Figure(go.Scatter(x=[r.threshold for r in sweep], y=[r.difference for r in sweep], mode='lines+markers', connectgaps=False))
fig.update_layout(xaxis_title='Minimum planned coverage', yaxis_title='B minus A')
st.plotly_chart(fig, width="stretch")
plain_rows = [r[:3] for r in robust_rows]
st.dataframe([{'Removed synthetic ID': i, 'Difference': d, 'Change': delta} for i,d,delta in leave_one_out(plain_rows)], hide_index=True)
if feature == 'mean_activity':
    stress, baseline = outlier_stress(plain_rows)
    st.dataframe([{'Perturbed synthetic ID (5x)': i, 'Difference': d} for i,d in stress], hide_index=True)
    st.caption('Artificial perturbation of one mean at a time; not a correction or a plausible device error model.')

# Phase 5: independent artificial feature fixture, not wearable cohort predictions.
from src.dashboard_ml import evaluate, NAMES
from sklearn.metrics import roc_curve, precision_recall_curve
@st.cache_data(show_spinner=False)
def ml_demo():
    return evaluate()
st.header('Synthetic machine learning benchmark')
st.caption('Independent 120-row artificial feature fixture; not derived from wearable recordings. Five stratified folds, one row per artificial participant, no tuning or clinical inference.')
y, results = ml_demo()
st.dataframe([{'Model': name, 'ROC-AUC': r['auc'], 'Average precision': r['ap'], 'Brier score': r['brier']} for name,r in results.items()],hide_index=True)
roc, pr, imp = go.Figure(), go.Figure(), go.Figure()
for name,r in results.items():
    fpr,tpr,_=roc_curve(y,r['probabilities']); precision,recall,_=precision_recall_curve(y,r['probabilities'])
    roc.add_scatter(x=fpr,y=tpr,name=name); pr.add_scatter(x=recall,y=precision,name=name)
    imp.add_scatter(x=r['importance'],y=NAMES,mode='markers',name=name)
roc.update_layout(xaxis_title='False positive rate',yaxis_title='True positive rate')
pr.update_layout(xaxis_title='Recall',yaxis_title='Precision')
imp.update_layout(xaxis_title='Mean held-out ROC-AUC decrease')
for fig in (roc,pr,imp): st.plotly_chart(fig,width="stretch")

from src.dashboard_ml_panel import uncertainty_rows
@st.cache_data(show_spinner=False)
def ml_uncertainty():
    labels, models = ml_demo()
    return uncertainty_rows(labels, models)
st.subheader('Conditional uncertainty of fixed OOF predictions')
st.dataframe(ml_uncertainty(), hide_index=True)
st.caption('1,000 stratified bootstrap replicates; seed 2026. Intervals condition on fixed out-of-fold predictions and do not capture retraining or external validation uncertainty.')
