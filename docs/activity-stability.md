# Synthetic hourly activity stability and variability

The prototype uses the longest contiguous run of complete 1,440-minute
calendar days, with earliest-run tie breaking. This is a proposed synthetic
engineering policy, not a frozen human-data eligibility rule. Hourly totals
are equivalent to hourly means for these scale-invariant ratios.

For n hourly values x, grand mean m, and 24 clock-hour means m_h:

- IS = (n/24) * sum_h((m_h-m)^2) / sum_t((x_t-m)^2)
- IV = n * sum_t((x_(t+1)-x_t)^2) / ((n-1) * sum_t((x_t-m)^2))

No circular last-to-first transition is added to IV. Missing or partial days
break the run. Both ratios are undefined for a constant series or when the
minimum run duration is unmet. The default two-day threshold is for
synthetic verification only, not a validated scientific duration criterion.

Run the synthetic tests:

    uv run --no-sync python -B -m unittest discover -s tests -p test_activity_stability.py -v

Storage is proportional to the longest retained hourly run, not the number
of minute observations. No runtime or memory benchmark is claimed.
Recorded clock time and activity counts cannot establish sleep, physiological
circadian phase or diagnosis. The longest-run selection can introduce
selection effects; freeze and justify the actual policy before human-data
extraction. Keep participant features and all private audit outputs local.
