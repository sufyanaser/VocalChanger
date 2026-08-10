## What changed

Describe the focused engine, workflow, update, or documentation change.

## Validation

- [ ] V04/V05 patch preparation completed when applicable
- [ ] `python -m py_compile app.py updater.py` and every Python file under `tools/`
- [ ] Engine start, health, interface, stop, and logs checked when engine control changed
- [ ] Checksum mismatch is rejected when updater behavior changed
- [ ] No private recordings, voices, models, credentials, or tokens are included

## Risk

Describe effects on WSL, Seed-VC, HQ-SVC, GPU detection, local paths, user recordings, update verification, and Windows packaging.
