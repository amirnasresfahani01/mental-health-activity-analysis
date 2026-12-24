# Data card: dashboard fixtures

Every fixture is generated in memory from a fixed seed. None contains or was derived from human recordings, and the app has no file upload or network input.

| Fixture | Contents | Used for |
| --- | --- | --- |
| Wearable cohort | 12 artificial participants, 7 scheduled days, one value per minute, seed 42 | Overview, Participant, Group contrast, Robustness |
| Teaching contrast | 40 artificial values, 20 per group | Bootstrap interval example |
| Model features | 120 artificial IDs, balanced labels, 4 Gaussian features, 8% missingness probability, seed 42 | Model benchmark |

The fixtures are independent. The model benchmark does not use features extracted from the wearable cohort.

## Built-in patterns

- Pattern B has 12 extra counts per minute between 10:00 and 17:00. The group difference is therefore known in advance.
- Some recordings lose a full day or a four-hour block. SYN-012 loses one hour every day and never has a complete day.
- The model labels shift three of the four features. The fourth, "noise", carries no signal.

## Limits

These are not population estimates. The missing blocks are a fixed pattern, not a model of device wear. There are no demographic attributes, so nothing here supports a fairness conclusion. Do not add human data or private outputs to these fixtures.
