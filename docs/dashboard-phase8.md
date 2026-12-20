# Acceptance checkpoint — blocked

Local candidate regression: 44 test entries, 41 successful, 3 errors caused by absent upstream imports. Two entries are failed module imports, so the count is not the eventual full test count. Python compilation succeeded. Direct Git access failed DNS resolution. Streamlit and Docker were unavailable.

## Integration procedure

Review and overlay candidate files on the original repository without replacing existing files blindly. Review upstream guard and lock before changing either. Run full upstream and dashboard tests, Streamlit AppTest and browser checks, then Docker build and smoke test. Capture screenshots only from a running synthetic dashboard.

Publication of reviewed nonconfidential files on the separate branch is authorized. Merge is not authorized. No human-data processing or clinical claims.
