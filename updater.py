from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

REPOSITORY = "sufyanaser/VocalChanger"
LATEST_RELEASE_API = f"https://api.github.com/repos/{REPOSITORY}/releases/latest"
USER_AGENT = "NAS-VocalChanger-Updater"


@dataclass(frozen=True)
class ReleaseInfo:
    version: str
    title: str
    notes: str
    exe_name: str
    exe_url: str
    checksum_url: str


def version_number(value: str) -> int:
    cleaned = value.strip().upper().lstrip("V")
    return int(cleaned) if cleaned.isdigit() else 0


def _request_json(url: str, timeout: int = 15) -> dict:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": "application/vnd.github+json"},
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def fetch_latest_release(current_version: str) -> ReleaseInfo | None:
    payload = _request_json(LATEST_RELEASE_API)
    version = str(payload.get("tag_name", "")).strip().upper()
    if version_number(version) <= version_number(current_version):
        return None

    assets = payload.get("assets") or []
    exe = next(
        (
            asset
            for asset in assets
            if str(asset.get("name", "")).lower().endswith(".exe")
            and "vocalchanger" in str(asset.get("name", "")).lower().replace(" ", "")
        ),
        None,
    )
    checksum = next(
        (asset for asset in assets if str(asset.get("name", "")).upper().startswith("SHA256SUMS-")),
        None,
    )
    if not exe or not checksum:
        raise RuntimeError("The latest release is missing the EXE or SHA256 checksum asset.")

    return ReleaseInfo(
        version=version,
        title=str(payload.get("name") or version),
        notes=str(payload.get("body") or ""),
        exe_name=str(exe["name"]),
        exe_url=str(exe["browser_download_url"]),
        checksum_url=str(checksum["browser_download_url"]),
    )


def _download(url: str, destination: Path, timeout: int = 180) -> None:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as response, destination.open("wb") as output:
        while True:
            block = response.read(1024 * 1024)
            if not block:
                break
            output.write(block)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def download_verified_release(release: ReleaseInfo) -> Path:
    update_dir = Path(tempfile.gettempdir()) / "NAS-VocalChanger-Update" / release.version
    update_dir.mkdir(parents=True, exist_ok=True)
    exe_path = update_dir / release.exe_name
    checksum_path = update_dir / f"SHA256SUMS-{release.version}.txt"

    _download(release.exe_url, exe_path)
    _download(release.checksum_url, checksum_path)

    checksum_text = checksum_path.read_text(encoding="utf-8-sig", errors="replace")
    expected = checksum_text.strip().split()[0].upper()
    actual = _sha256(exe_path)
    if not expected or expected != actual:
        exe_path.unlink(missing_ok=True)
        raise RuntimeError("Update verification failed: SHA256 checksum mismatch.")
    return exe_path


def running_as_frozen_exe() -> bool:
    return bool(getattr(sys, "frozen", False)) and Path(sys.executable).suffix.lower() == ".exe"


def schedule_replace_and_restart(downloaded_exe: Path) -> None:
    if not running_as_frozen_exe():
        raise RuntimeError("Automatic replacement is available only in the packaged EXE build.")

    current_exe = Path(sys.executable).resolve()
    script = downloaded_exe.parent / "apply_update.cmd"
    script.write_text(
        "@echo off\r\n"
        "setlocal\r\n"
        "timeout /t 2 /nobreak >nul\r\n"
        f'copy /y "{downloaded_exe}" "{current_exe}" >nul\r\n'
        "if errorlevel 1 (\r\n"
        "  timeout /t 2 /nobreak >nul\r\n"
        f'  copy /y "{downloaded_exe}" "{current_exe}" >nul\r\n'
        ")\r\n"
        f'start "" "{current_exe}"\r\n'
        'del "%~f0"\r\n',
        encoding="utf-8",
    )
    creation_flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    subprocess.Popen(["cmd.exe", "/c", str(script)], creationflags=creation_flags)


__all__ = [
    "ReleaseInfo",
    "download_verified_release",
    "fetch_latest_release",
    "running_as_frozen_exe",
    "schedule_replace_and_restart",
]
