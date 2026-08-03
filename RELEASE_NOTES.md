# NAS VocalChanger V04

WSL distribution detection and HQ-SVC setup repair release.

## Fixed
- Detects the actual installed Ubuntu distribution name instead of requiring the exact name `Ubuntu`.
- Supports common WSL names such as `Ubuntu-24.04`, `Ubuntu-22.04`, and other Ubuntu-prefixed distributions.
- Cleans hidden null characters returned by some Windows/WSL command combinations.
- Prevents the application from incorrectly reporting `WSL Ubuntu is not available` when Ubuntu is already installed.
- Prevents unnecessary repeated `wsl --install` attempts that produce `ERROR_ALREADY_EXISTS`.

## Validation
- The release build applies the V04 source patch before compilation.
- Python syntax validation runs before PyInstaller.
- The detected distribution name is reused for setup, start, stop, status checks, and NVIDIA diagnostics.

## Existing HQ-SVC features
- One-click HQ-SVC installation and repair inside WSL.
- Start, stop, status detection, browser opening, and GPU diagnostics.
- Local interface at `http://127.0.0.1:7861`.
- HQ-SVC remains isolated from Seed-VC.

## Version policy
Every development release uses a new sequential number: V01, V02, V03, V04, and so on. Existing release files are not overwritten.
