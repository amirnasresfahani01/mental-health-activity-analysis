# Depresjon dataset: provenance and access

The versioned Zenodo record is the acquisition source for this project.

## Sources

- Publisher: Simula Research Laboratory, https://datasets.simula.no/depresjon/
- Dataset DOI: https://doi.org/10.5281/zenodo.1219550
- NLM Dataset Catalog: https://datasetcatalog.nlm.nih.gov/dataset?q=0002042471
- OpenAIRE record: https://explore.openaire.eu/search/dataset?pid=10.5281%2Fzenodo.1219549
- Dataset paper: Garcia-Ceja, E., Riegler, M., Jakobsen, P., Torresen, J., Nordgreen, T., Oedegaard, K. J., & Fasmer, O. B. (2018). Depresjon: A Motor Activity Database of Depression Episodes in Unipolar and Bipolar Patients. Proceedings of the 9th ACM Multimedia Systems Conference. https://doi.org/10.1145/3204949.3208125

The [Zenodo record](https://zenodo.org/records/1219550) publishes `depresjon-dataset.zip` at 4,266,305 bytes with MD5 `6c96ed5ec92ef551b2db1c7f1276809d` and licence CC BY-NC 4.0. Use the record's file link and match the published byte count and checksum. The legacy Simula download is listed separately and its bytes are not assumed to be interchangeable. See [local-only preflight](../docs/data_preflight.md).

## Reported usage conditions

The NLM catalog lists CC BY-NC 4.0. The catalog and OpenAIRE reproduce research/education-only terms and require written permission for other uses, including commercial use. Cite the dataset paper. Keep raw and participant-level derived data out of this public repository; no re-identification. Dataset terms are separate from any future software licence. Review institutional ethics and data handling requirements before extending use.

## Expected dataset structure (publisher documentation, not observed files)

The publisher reports 23 participants experiencing unipolar or bipolar depression and 32 controls, with wrist actigraphy aggregated into minute-level activity counts. The legacy Simula page labels its download `depresjon.zip`.

| Expected item | Meaning |
| --- | --- |
| condition/ | Participant recordings in the depression group |
| control/ | Participant recordings in the control group |
| scores.csv | Participant metadata and clinical ratings |
| timestamp | Time of activity observation |
| date | Measurement date |
| activity | Recorded movement intensity/count, not a validated step or sleep measure |

The publisher describes additional metadata including number, days, gender, age, afftype, melanch, inpatient, edu, marriage, work, madrs1 and madrs2. Verify actual headers, types, missing values and coding conventions after acquisition; do not assume all fields are populated or applicable to both groups.

## Acquisition checklist (pending)

1. Confirm the primary repository record, exact version, licence and download link. Record source URL, date, archive size and publisher checksum if available.
2. Keep the original archive in approved encrypted, access-restricted local storage outside the checkout. Compute SHA-256 and compare publisher checksum using the corresponding algorithm if provided. Do not upload the archive to GitHub or an unapproved cloud service.
3. Inspect archive members for unsafe paths before extraction. After reviewing the inventory, extract only if needed into a separate approved encrypted local directory outside the checkout, without overwriting existing files.
4. Inventory files and reconcile participant counts and identifiers against the documented cohort. Record actual row counts, date ranges, duplicates, timestamp spacing, missingness and recording coverage. Do not publish participant-level inventories.
5. Freeze preprocessing and inclusion rules before comparing groups. Use the participant as the independent unit of analysis. Distinguish zero activity from missing observations; neither is automatically sleep.
6. Maintain a private provenance record and publish only reviewed non-sensitive aggregate documentation.

Public examples and CI use synthetic fixtures. This page documents publisher metadata and the acquisition procedure.
