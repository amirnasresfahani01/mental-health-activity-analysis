# Verified grouped full-refit bootstrap

**Artificial participants only.** See [method](refit_bootstrap.md). All 200 attempted stratified resamples completed, with five model refits each and five original baseline fits. The two operating systems produced identical parsed outputs.

| Metric | Original estimate | Conditional lower | Conditional upper | Refit lower | Refit upper |
| --- | ---: | ---: | ---: | ---: | ---: |
| roc_auc | 0.613125 | 0.490000 | 0.728781 | 0.371469 | 0.740328 |
| average_precision | 0.632685 | 0.534041 | 0.747381 | 0.430840 | 0.749100 |
| brier_score | 0.238319 | 0.218096 | 0.258403 | 0.206758 | 0.278992 |

The refit AUC spread is wider by 54.48% in this experiment. All three refit spreads include their balanced-prevalence reference (AUC 0.5, AP 0.5, Brier 0.25). The two procedures use different resampling counts (200 versus 2,000), and the refit procedure changes the distinct-participant composition and fold training sizes. Do not attribute the entire difference to training variation or treat the spreads as coverage-validated confidence intervals.

Evidence: [locked CI run 48447869696](https://github.com/amirnasresfahani01/mental-health-activity-analysis/actions/runs/48447869696), head `6e574ba4d0386f97828dd2a22550315557e836e7`, Windows job 148816163352 and Ubuntu job 148816163720, each with 231 successful tests. Both original parsed outputs are preserved in [JSON](verified-refit-bootstrap.json).

Reproduce: `uv run --no-sync python -B -m examples.synthetic_refit_bootstrap`.
No external validation or clinical inference.
