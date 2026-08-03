# NAS VocalChanger V02

First cleanup and reliability release.

## Improvements
- Removed the hardcoded `H:\` workspace dependency.
- New portable default workspace under the user's Documents folder.
- Arabic project names are preserved instead of being replaced with `PROJECT`.
- Project operations are appended to one manifest instead of overwriting `project.json`.
- Added atomic JSON writes to reduce the risk of damaged configuration files.
- Added validation for supported audio formats and invalid Source/Reference selection.
- Added persistent workspace settings under `%APPDATA%\NAS VocalChanger`.
- Added local error logging in `app.log`.
- Added current-project and workspace shortcuts.
- Added the application version to the window title.
- Cleaned naming, constants, folder creation, and platform path handling.

## Supported audio containers
WAV, FLAC, MP3, M4A, AIFF and AIF.

## Version policy
Every development release uses a new sequential number: V01, V02, V03, and so on. Existing release files are not overwritten.
