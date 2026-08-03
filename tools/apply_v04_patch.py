from __future__ import annotations

from pathlib import Path

APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


def replace_once(text: str, old: str, new: str) -> str:
    if old not in text:
        raise RuntimeError(f"Required V04 patch target was not found:\n{old[:160]}")
    return text.replace(old, new, 1)


def main() -> None:
    text = APP_PATH.read_text(encoding="utf-8")

    text = replace_once(text, 'APP_VERSION = "V03"', 'APP_VERSION = "V04"')

    old_constant = 'HQ_DISTRO = "Ubuntu"'
    new_constant = '''def detect_wsl_ubuntu() -> str:\n    """Return the real installed Ubuntu distribution name used by WSL."""\n    if sys.platform != "win32":\n        return "Ubuntu"\n\n    flags = subprocess.CREATE_NO_WINDOW\n    try:\n        result = subprocess.run(\n            ["wsl.exe", "-l", "-q"],\n            capture_output=True,\n            timeout=15,\n            creationflags=flags,\n            check=False,\n        )\n    except (OSError, subprocess.SubprocessError):\n        return "Ubuntu"\n\n    raw = result.stdout or b""\n    decoded = ""\n    for encoding in ("utf-16-le", "utf-8", "cp1252"):\n        try:\n            candidate = raw.decode(encoding).replace("\\x00", "")\n        except UnicodeDecodeError:\n            continue\n        if candidate.strip():\n            decoded = candidate\n            break\n\n    names = [line.strip() for line in decoded.splitlines() if line.strip()]\n    for name in names:\n        if name.casefold() == "ubuntu":\n            return name\n    for name in names:\n        if name.casefold().startswith("ubuntu"):\n            return name\n    return "Ubuntu"\n\n\nHQ_DISTRO = detect_wsl_ubuntu()'''
    text = replace_once(text, old_constant, new_constant)

    old_available = '''    def _wsl_available(self) -> bool:\n        try:\n            result = run_hidden(["wsl.exe", "-l", "-q"])\n            return result.returncode == 0 and HQ_DISTRO.lower() in result.stdout.lower()\n        except (OSError, subprocess.SubprocessError):\n            return False\n'''
    new_available = '''    def _wsl_available(self) -> bool:\n        try:\n            result = run_hidden(["wsl.exe", "-l", "-q"])\n            output = (result.stdout or "").replace("\\x00", "")\n            installed = [line.strip().casefold() for line in output.splitlines() if line.strip()]\n            target = HQ_DISTRO.casefold()\n            return result.returncode == 0 and any(\n                name == target or name.startswith("ubuntu") for name in installed\n            )\n        except (OSError, subprocess.SubprocessError):\n            return False\n'''
    text = replace_once(text, old_available, new_available)

    text = text.replace("WSL Ubuntu is not available.", f"WSL distribution was not detected. Expected: {{HQ_DISTRO}}")
    text = text.replace("WSL Ubuntu غير مثبت.", "لم يتم العثور على توزيعة Ubuntu داخل WSL.")
    text = text.replace("WSL Ubuntu غير جاهز.", "توزيعة Ubuntu داخل WSL غير جاهزة.")

    APP_PATH.write_text(text, encoding="utf-8", newline="\n")
    print(f"Applied V04 patch to {APP_PATH}")


if __name__ == "__main__":
    main()
