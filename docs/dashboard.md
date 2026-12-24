# Wearable Activity Research Lab

An interactive dashboard that takes minute-level activity recordings from data quality checks to participant-level features, group contrasts, robustness checks and model evaluation.

**All data are synthetic.** The dashboard is a demonstration of methods and software. It is not a clinical tool, and its numbers say nothing about people.

![Overview tab with cohort totals, the average day per cohort and a coverage heatmap](assets/dashboard-overview.png)

## Run it

You need [uv](https://docs.astral.sh/uv/). The dashboard packages are locked in their own dependency group, so the core project stays small.

```sh
uv python install 3.12.16
uv sync --locked --group dashboard --python 3.12.16 --no-python-downloads
uv run --no-sync python -m streamlit run src/dashboard_app.py
```

Or use Docker:

```sh
docker build -t activity-dashboard .
docker run --rm --read-only --tmpfs /tmp -p 127.0.0.1:8501:8501 activity-dashboard
```

Then open <http://127.0.0.1:8501>. There is no hosted demo.

## What each tab answers

| Tab | Question | Method |
| --- | --- | --- |
| Overview | How complete are the recordings, and what does an average day look like? | Coverage against the full schedule; equal weight per participant |
| Participant | What does one recording support? | 11 features, each with an explicit eligibility status |
| Group contrast | How do the two synthetic cohorts differ? | Mean difference, Hedges' g, participant bootstrap |
| Robustness | Does the contrast depend on inclusion rules or one participant? | Coverage sweep, leave-one-out, outlier stress |
| Model benchmark | How well do two baseline models separate artificial labels? | Five stratified folds, conditional bootstrap intervals |

![Participant tab showing gaps in a recording](assets/dashboard-participant.png)

![Model benchmark tab with intervals, ROC and precision–recall curves](assets/dashboard-model-benchmark.png)

## Design decisions

- **Participants are the unit of analysis.** Minutes from one person are not independent, so nothing is resampled by minute.
- **Absent data stay visible.** Coverage uses all scheduled minutes, gaps are not bridged and an undefined feature is never shown as zero.
- **Intervals need enough data.** The wearable cohort has at most six participants per group, so its contrast has no interval. A separate teaching fixture shows what an interval looks like.
- **Two implementations must agree.** The single-pass extractor is compared with the reference extractor on every field before the values are used.
- **Preprocessing stays inside the folds.** Imputation and scaling are fitted on training data only.

![Architecture](assets/dashboard-architecture.svg)

## Reproduce the numbers and figures

```sh
uv run --no-sync python -B -m examples.generate_dashboard_figures
uv run --no-sync python -B -m unittest discover -s tests -p "test_dashboard*.py" -v
```

The first command rewrites the [metric evidence](verified-dashboard-benchmark.json) and the two figures below. The tests recompute every published number and compare it with that file and with the model card. The three screenshots above were captured from the running app.

![Teaching contrast, its interval and coverage sensitivity](assets/dashboard-statistics.png)

![ROC, precision–recall, permutation importance and metric intervals](assets/dashboard-models.png)

## More detail

[Data card](dashboard-data-card.md) · [Model card](dashboard-model-card.md) · [Development history](dashboard-history.md) · [Release checklist](dashboard-release-checklist.md)
