from __future__ import annotations

from pathlib import Path

APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


def main() -> None:
    text = APP_PATH.read_text(encoding="utf-8")

    replacements = {
        'f"Seed-VC was not found at:\n{SEED_ROOT}"': 'f"Seed-VC was not found at:\\n{SEED_ROOT}"',
        'f"Update check failed:\n{exc}"': 'f"Update check failed:\\n{exc}"',
        'f"A new version is available: {release.version}\n\n"': 'f"A new version is available: {release.version}\\n\\n"',
        'f"Update installation failed:\n{exc}"': 'f"Update installation failed:\\n{exc}"',
    }

    missing: list[str] = []
    for broken, fixed in replacements.items():
        if broken not in text:
            missing.append(repr(broken))
            continue
        text = text.replace(broken, fixed)

    if missing:
        raise RuntimeError(
            "Expected generated V05 string patterns were not found:\n" + "\n".join(missing)
        )

    APP_PATH.write_text(text, encoding="utf-8", newline="\n")
    print(f"Repaired generated V05 source strings in {APP_PATH}")


if __name__ == "__main__":
    main()
