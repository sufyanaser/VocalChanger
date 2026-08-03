# NAS VocalChanger V05

Seed-VC desktop integration, application branding, and automatic update release.

## Seed-VC Engine
- Added a dedicated `Seed-VC Engine` tab.
- Detects the existing installation at `H:\AI-Audio\SeedVC`.
- Starts Seed-VC with its own Python environment and `--fp16 True`.
- Opens the local interface automatically at `http://127.0.0.1:7860`.
- Added start, stop, refresh, open-interface, open-folder, and log controls.
- Does not reinstall or modify the existing Seed-VC environment.
- Writes Seed-VC startup output to `%APPDATA%\NAS VocalChanger\seedvc.log`.

## Automatic Updates
- Added an in-app update checker connected to GitHub Releases.
- Checks for newer sequential versions such as V06 and V07.
- Downloads the new EXE automatically after user approval.
- Downloads and verifies the matching `SHA256SUMS` asset before installation.
- Replaces the current EXE after the application closes and restarts the updated version.
- Removes the need to manually visit Releases and download every new version.

## Application Icon
- Uses the repository asset `VocalChanger.ico` as the Windows EXE icon.
- Embeds the icon in the PyInstaller package.
- Applies the same icon to the application window and Windows taskbar entry.

## Existing Engines
- Seed-VC local interface: `http://127.0.0.1:7860`.
- HQ-SVC local interface: `http://127.0.0.1:7861`.
- HQ-SVC remains isolated inside WSL Ubuntu.

## Version Policy
Every development release uses a new sequential number: V01, V02, V03, V04, V05, and so on. Existing release assets are not overwritten.
