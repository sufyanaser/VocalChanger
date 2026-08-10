# Contributing

## Scope

Keep changes focused and preserve the isolation between Seed-VC on Windows and HQ-SVC inside WSL Ubuntu. Do not add model downloads, environment modification, telemetry, or remote voice uploads without an explicit product and security decision.

## Validation

The repository stores generated release source through versioned patch scripts. Validate the same preparation path used by CI:

```powershell
$version = (Get-Content VERSION -Raw).Trim()
if ($version -in @('V04', 'V05')) { python tools/apply_v04_patch.py }
if ($version -eq 'V05') {
  python tools/apply_v05_patch.py
  python tools/fix_v05_generated_source.py
}
python -m py_compile app.py updater.py
Get-ChildItem tools -Filter '*.py' -File | ForEach-Object {
  python -m py_compile $_.FullName
}
```

For engine-control changes, test start, health refresh, open interface, stop, and log access. For updater changes, use a safe test repository or mock data and verify refusal on checksum mismatch.

Pull requests target `main` because this repository currently has no `develop` branch. The release workflow is path-filtered; version or executable changes must use a new sequential version and must not overwrite prior release assets.
