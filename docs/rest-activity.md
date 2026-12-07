# Synthetic rest-activity amplitude features

This prototype operates on the mean 24-hour clock-hour profile produced by
the complete-day hourly feature extractor. M10 and L5 are respectively the
maximum ten-hour and minimum five-hour circular moving means. Candidate
windows begin at integer clock hours, may cross midnight, and use the earliest
start hour in ties. Relative amplitude is (M10 - L5) / (M10 + L5), undefined
for an all-zero profile. No missing observations are imputed.

Run the synthetic tests:

    uv run --no-sync python -B -m unittest discover -s tests -p test_rest_activity.py -v

These are descriptive clock-hour features, not validated circadian phase,
sleep, non-wear, or diagnostic measures. Hourly resolution differs from
minute-resolution moving-window definitions. A profile averaged across days
also differs from averaging the separate daily extrema. Freeze the exact
definition, minimum eligible recording duration, and clock handling before
human-data extraction. No human-data results are produced. Participant
features and private audit outputs must remain in approved local storage.
