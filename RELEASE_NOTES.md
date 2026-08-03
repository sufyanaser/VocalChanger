# NAS VocalChanger V03

HQ-SVC desktop integration release.

## New
- Added a dedicated `HQ-SVC Engine` tab.
- Added first-time HQ-SVC setup through WSL Ubuntu.
- Uses the official HQ-SVC repository and published environment archive.
- Added one-click `Start and Open`, `Open Interface`, and `Stop Engine` controls.
- Added automatic server readiness detection at `http://127.0.0.1:7861`.
- Added WSL, installation, and online/offline status reporting.
- Added WSL and NVIDIA GPU diagnostics.
- Added an HQ-SVC workspace shortcut for Input, Reference, Output, Approved, Rejected, and Logs.
- Project manifests now identify HQ-SVC as the selected engine.

## Reliability
- HQ-SVC runs in an isolated WSL environment and does not modify Seed-VC.
- The application waits for the local server before opening the browser.
- Startup output is written inside WSL to `~/HQ-SVC/hqsvc.log`.
- The official segmentation-fault workaround (`unset LD_LIBRARY_PATH`) is included in the generated launcher.
- First-time installation runs in a visible terminal so Ubuntu password prompts and download progress remain visible.

## Requirements
- Windows 10 or Windows 11 with WSL 2.
- Ubuntu distribution named `Ubuntu`.
- NVIDIA GPU available inside WSL.
- Internet connection for the first installation.

## Version policy
Every development release uses a new sequential number: V01, V02, V03, and so on. Existing release files are not overwritten.
