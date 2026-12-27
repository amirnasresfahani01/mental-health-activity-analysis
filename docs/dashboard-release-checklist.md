# Dashboard release checklist

- [x] Dashboard source, tests and figures are on the feature branch.
- [x] Dependencies resolved by uv in a separate locked group; the four core pins are unchanged.
- [x] Full regression passes locally on Python 3.12.16 in the standard-library, core and dashboard environments.
- [x] App exercised in tests for every participant and feature; screenshots captured from the running app.
- [x] Container built, started as a non-root user on a read-only file system and smoke-tested.
- [x] Repository path guard extended by exact file names only.
- [ ] CI passes on the exact pull request commit, on Ubuntu and Windows.
- [ ] Open Pillow advisory resolved or accepted by the maintainer. See [dependency security](dependency-security.md#open-advisory-in-the-dashboard-group).
- [ ] Final confidentiality review by the maintainer.
- [ ] Maintainer approval to merge.
