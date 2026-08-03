from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import traceback
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

APP_NAME = "NAS VocalChanger"
APP_VERSION = "V03"
HQ_URL = "http://127.0.0.1:7861"
HQ_DISTRO = "Ubuntu"
SUPPORTED_AUDIO = {".wav", ".flac", ".mp3", ".m4a", ".aiff", ".aif"}
AUDIO_TYPES = [("Audio files", "*.wav *.flac *.mp3 *.m4a *.aiff *.aif"), ("All files", "*.*")]
APP_DATA = Path(os.getenv("APPDATA", Path.home())) / APP_NAME
SETTINGS_FILE = APP_DATA / "settings.json"
LOG_FILE = APP_DATA / "app.log"
DEFAULT_WORKSPACE = Path.home() / "Documents" / APP_NAME / "Projects"
HQ_WORKSPACE = Path(r"H:\AI-Audio\HQ-SVC\Workspace")
PROJECT_FOLDERS = ("Input", "Reference", "Output", "Approved", "Rejected", "Logs", "Config")

HQ_SETUP_SCRIPT = r'''#!/usr/bin/env bash
set -euo pipefail

ROOT="$HOME/HQ-SVC"
ENV_ARCHIVE="$ROOT/environment.tar.gz"
MARKER="$ROOT/venv/.nas_ready"

echo "=== NAS HQ-SVC Setup ==="
echo "Install root: $ROOT"

if ! command -v git >/dev/null 2>&1 || ! command -v wget >/dev/null 2>&1; then
  echo "Installing required Ubuntu packages..."
  sudo apt-get update
  sudo apt-get install -y git wget tar
fi

if [ ! -d "$ROOT/.git" ]; then
  git clone https://github.com/ShawnPi233/HQ-SVC.git "$ROOT"
else
  echo "HQ-SVC repository already exists."
fi

cd "$ROOT"

if [ ! -f "$ENV_ARCHIVE" ]; then
  echo "Downloading official HQ-SVC environment..."
  wget -c https://huggingface.co/shawnpi/HQ-SVC/resolve/main/environment.tar.gz -O "$ENV_ARCHIVE"
fi

if [ ! -f "$MARKER" ]; then
  rm -rf "$ROOT/venv"
  mkdir -p "$ROOT/venv"
  tar -xzf "$ENV_ARCHIVE" -C "$ROOT/venv"
  touch "$MARKER"
fi

cat > "$ROOT/start_hqsvc.sh" <<'EOS'
#!/usr/bin/env bash
set -e
cd "$HOME/HQ-SVC"
source venv/bin/activate
unset LD_LIBRARY_PATH
export GRADIO_SERVER_NAME=127.0.0.1
export GRADIO_SERVER_PORT=7861
exec python gradio_app.py
EOS
chmod +x "$ROOT/start_hqsvc.sh"

cat > "$ROOT/stop_hqsvc.sh" <<'EOS'
#!/usr/bin/env bash
pkill -f "python gradio_app.py" 2>/dev/null || true
EOS
chmod +x "$ROOT/stop_hqsvc.sh"

echo
nvidia-smi || true
echo
printf '%s\n' "HQ-SVC setup completed." "Start URL: http://127.0.0.1:7861"
read -r -p "Press Enter to close..."
'''


def safe_name(value: str, fallback: str = "UNTITLED") -> str:
    value = value.strip()
    value = "".join(char if (char.isalnum() or char in "-_") else "_" for char in value)
    value = re.sub(r"_+", "_", value).strip("_")
    return value or fallback


def read_json(path: Path, fallback):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return fallback


def write_json_atomic(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(path)


def log_error(exc: BaseException) -> None:
    APP_DATA.mkdir(parents=True, exist_ok=True)
    with LOG_FILE.open("a", encoding="utf-8") as handle:
        handle.write(f"\n[{datetime.now().isoformat(timespec='seconds')}] {type(exc).__name__}: {exc}\n")
        handle.write(traceback.format_exc())


def validate_audio(path: Path, label: str) -> None:
    if not path.is_file():
        raise ValueError(f"حدد ملف {label} صحيحاً.")
    if path.suffix.lower() not in SUPPORTED_AUDIO:
        raise ValueError(f"صيغة ملف {label} غير مدعومة: {path.suffix or 'بدون امتداد'}")


def copy_unique(source: Path, destination_dir: Path, stem: str) -> Path:
    destination_dir.mkdir(parents=True, exist_ok=True)
    destination = destination_dir / f"{stem}{source.suffix.lower()}"
    revision = 2
    while destination.exists():
        destination = destination_dir / f"{stem}_V{revision:02d}{source.suffix.lower()}"
        revision += 1
    shutil.copy2(source, destination)
    return destination


def run_hidden(command: list[str], timeout: int = 15) -> subprocess.CompletedProcess[str]:
    flags = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
    return subprocess.run(command, capture_output=True, text=True, timeout=timeout, creationflags=flags, check=False)


class VocalChangerApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        settings = read_json(SETTINGS_FILE, {})
        workspace = settings.get("workspace") or str(DEFAULT_WORKSPACE)

        self.title(f"{APP_NAME} {APP_VERSION}")
        self.geometry("850x650")
        self.minsize(790, 600)
        self.protocol("WM_DELETE_WINDOW", self.on_close)

        self.workspace = tk.StringVar(value=workspace)
        self.project = tk.StringVar()
        self.source = tk.StringVar()
        self.reference = tk.StringVar()
        self.section = tk.StringVar(value="CHOIR")
        self.role = tk.StringVar(value="TENOR")
        self.take = tk.IntVar(value=1)
        self.voice = tk.StringVar(value="VOICE_B")
        self.status = tk.StringVar(value="جاهز")
        self.hq_status = tk.StringVar(value="HQ-SVC: Checking...")
        self.hq_details = tk.StringVar(value=f"Local URL: {HQ_URL}")

        self._build_ui()
        self._update_preview()
        self.after(400, self.refresh_hq_status)

    def _build_ui(self) -> None:
        header = ttk.Frame(self, padding=(18, 14, 18, 6))
        header.pack(fill="x")
        ttk.Label(header, text=APP_NAME, font=("Segoe UI", 18, "bold")).pack(side="left")
        ttk.Label(header, text=APP_VERSION).pack(side="right")

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=14, pady=(4, 14))

        project_tab = ttk.Frame(notebook, padding=16)
        hq_tab = ttk.Frame(notebook, padding=16)
        notebook.add(project_tab, text="Project Intake")
        notebook.add(hq_tab, text="HQ-SVC Engine")

        self._build_project_tab(project_tab)
        self._build_hq_tab(hq_tab)

    def _build_project_tab(self, root: ttk.Frame) -> None:
        root.columnconfigure(1, weight=1)
        ttk.Label(root, text="تنظيم ملفات التحويل الصوتي وتجهيز المشروع", foreground="#555555").grid(
            row=0, column=0, columnspan=3, sticky="w", pady=(0, 12)
        )
        self._path_row(root, 1, "Workspace", self.workspace, self._browse_workspace)
        ttk.Label(root, text="Project name").grid(row=2, column=0, sticky="w", pady=6)
        ttk.Entry(root, textvariable=self.project).grid(row=2, column=1, columnspan=2, sticky="ew", pady=6)
        self._path_row(root, 3, "Source vocal", self.source, self._browse_source)
        self._path_row(root, 4, "Reference voice", self.reference, self._browse_reference)

        options = ttk.LabelFrame(root, text="File context", padding=12)
        options.grid(row=5, column=0, columnspan=3, sticky="ew", pady=(14, 10))
        for index in range(4):
            options.columnconfigure(index, weight=1)
        self._combo(options, 0, "Section", self.section, ("CHOIR", "LEAD", "DOUBLE", "HARMONY", "ADLIB"))
        self._combo(options, 1, "Role", self.role, ("SOPRANO", "ALTO", "TENOR", "BARITONE", "BASS", "UNISON"))
        ttk.Label(options, text="Take").grid(row=0, column=2, sticky="w")
        ttk.Spinbox(options, textvariable=self.take, from_=1, to=99, width=8).grid(row=1, column=2, sticky="ew", padx=8)
        self._combo(options, 3, "Target voice", self.voice, (
            "VOICE_B", "VOICE_C", "VOICE_D", "WARM_MALE", "BRIGHT_MALE", "DEEP_MALE"
        ), editable=True)

        preview_box = ttk.LabelFrame(root, text="Generated names", padding=12)
        preview_box.grid(row=6, column=0, columnspan=3, sticky="ew", pady=10)
        self.preview = ttk.Label(preview_box, text="—", font=("Consolas", 10))
        self.preview.pack(anchor="w")
        for variable in (self.project, self.section, self.role, self.take, self.voice):
            variable.trace_add("write", lambda *_: self._update_preview())

        actions = ttk.Frame(root)
        actions.grid(row=7, column=0, columnspan=3, sticky="ew", pady=(12, 4))
        ttk.Button(actions, text="Create project and copy files", command=self.create_project).pack(side="left")
        ttk.Button(actions, text="Open project", command=self.open_current_project).pack(side="left", padx=8)
        ttk.Button(actions, text="Open workspace", command=self.open_workspace).pack(side="left")
        ttk.Button(actions, text="Clear", command=self.clear_form).pack(side="right")

        ttk.Separator(root).grid(row=8, column=0, columnspan=3, sticky="ew", pady=14)
        ttk.Label(root, textvariable=self.status).grid(row=9, column=0, columnspan=3, sticky="w")

    def _build_hq_tab(self, root: ttk.Frame) -> None:
        root.columnconfigure(0, weight=1)
        status_box = ttk.LabelFrame(root, text="Engine status", padding=16)
        status_box.grid(row=0, column=0, sticky="ew")
        ttk.Label(status_box, textvariable=self.hq_status, font=("Segoe UI", 15, "bold")).pack(anchor="w")
        ttk.Label(status_box, textvariable=self.hq_details).pack(anchor="w", pady=(5, 0))

        actions = ttk.LabelFrame(root, text="Controls", padding=16)
        actions.grid(row=1, column=0, sticky="ew", pady=14)
        ttk.Button(actions, text="Start and Open", command=self.start_hqsvc).pack(side="left")
        ttk.Button(actions, text="Open Interface", command=self.open_hq_interface).pack(side="left", padx=8)
        ttk.Button(actions, text="Stop Engine", command=self.stop_hqsvc).pack(side="left")
        ttk.Button(actions, text="Refresh", command=self.refresh_hq_status).pack(side="left", padx=8)

        setup = ttk.LabelFrame(root, text="First-time setup", padding=16)
        setup.grid(row=2, column=0, sticky="ew")
        ttk.Label(
            setup,
            text=(
                "Run once to prepare HQ-SVC inside WSL Ubuntu. The setup downloads the official repository "
                "and environment, then creates one-click start/stop scripts."
            ),
            wraplength=740,
        ).pack(anchor="w")
        ttk.Button(setup, text="Install / Repair HQ-SVC", command=self.setup_hqsvc).pack(anchor="w", pady=(12, 0))

        workspace = ttk.LabelFrame(root, text="Audio workspace", padding=16)
        workspace.grid(row=3, column=0, sticky="ew", pady=14)
        ttk.Label(workspace, text=str(HQ_WORKSPACE), font=("Consolas", 10)).pack(anchor="w")
        ttk.Button(workspace, text="Open HQ-SVC Workspace", command=self.open_hq_workspace).pack(anchor="w", pady=(10, 0))

        diagnostics = ttk.Frame(root)
        diagnostics.grid(row=4, column=0, sticky="ew")
        ttk.Button(diagnostics, text="View App Log", command=self.open_log).pack(side="left")
        ttk.Button(diagnostics, text="Check WSL / GPU", command=self.show_diagnostics).pack(side="left", padx=8)

    def _path_row(self, parent, row: int, title: str, variable: tk.StringVar, command) -> None:
        ttk.Label(parent, text=title).grid(row=row, column=0, sticky="w", pady=6)
        ttk.Entry(parent, textvariable=variable).grid(row=row, column=1, sticky="ew", pady=6)
        ttk.Button(parent, text="Browse", command=command).grid(row=row, column=2, padx=(8, 0), pady=6)

    @staticmethod
    def _combo(parent, column: int, title: str, variable: tk.Variable, values, editable: bool = False) -> None:
        ttk.Label(parent, text=title).grid(row=0, column=column, sticky="w")
        ttk.Combobox(parent, textvariable=variable, state="normal" if editable else "readonly", values=values).grid(
            row=1, column=column, sticky="ew", padx=(0 if column == 0 else 8, 0 if column == 3 else 8)
        )

    def _browse_workspace(self) -> None:
        selected = filedialog.askdirectory(initialdir=self.workspace.get() or str(DEFAULT_WORKSPACE))
        if selected:
            self.workspace.set(selected)

    def _browse_source(self) -> None:
        selected = filedialog.askopenfilename(filetypes=AUDIO_TYPES)
        if selected:
            self.source.set(selected)

    def _browse_reference(self) -> None:
        selected = filedialog.askopenfilename(filetypes=AUDIO_TYPES)
        if selected:
            self.reference.set(selected)

    def _names(self) -> tuple[str, str, str, str]:
        project = safe_name(self.project.get(), "PROJECT")
        section = safe_name(self.section.get()).upper()
        role = safe_name(self.role.get()).upper()
        voice = safe_name(self.voice.get(), "VOICE_B").upper()
        take = max(1, int(self.take.get() or 1))
        return project, f"SRC_{section}_{role}_T{take:02d}", f"REF_{voice}", f"SVC_{section}_{role}_T{take:02d}_{voice}.wav"

    def _update_preview(self) -> None:
        try:
            project, source_name, reference_name, output_name = self._names()
            self.preview.config(text=f"{project} | {source_name} | {reference_name} | {output_name}")
        except (tk.TclError, ValueError):
            self.preview.config(text="تحقق من رقم Take")

    def create_project(self) -> None:
        try:
            if not self.project.get().strip():
                raise ValueError("اكتب اسم المشروع.")
            source = Path(self.source.get())
            reference = Path(self.reference.get())
            validate_audio(source, "Source Vocal")
            validate_audio(reference, "Reference Voice")
            if source.resolve() == reference.resolve():
                raise ValueError("ملف Source وملف Reference يجب أن يكونا مختلفين.")

            workspace = Path(self.workspace.get()).expanduser()
            project_name, source_name, reference_name, output_name = self._names()
            project_root = workspace / project_name
            folders = {name.lower(): project_root / name for name in PROJECT_FOLDERS}
            for folder in folders.values():
                folder.mkdir(parents=True, exist_ok=True)

            copied_source = copy_unique(source, folders["input"], source_name)
            copied_reference = copy_unique(reference, folders["reference"], reference_name)
            manifest_path = folders["config"] / "project.json"
            manifest = read_json(manifest_path, {
                "schema_version": 3,
                "project": project_name,
                "created_at": datetime.now().isoformat(timespec="seconds"),
                "items": [],
            })
            manifest.setdefault("items", []).append({
                "id": datetime.now().strftime("%Y%m%d-%H%M%S-%f"),
                "added_at": datetime.now().isoformat(timespec="seconds"),
                "engine": "HQ-SVC",
                "section": self.section.get(),
                "role": self.role.get(),
                "take": max(1, int(self.take.get())),
                "target_voice": self.voice.get(),
                "source_file": str(copied_source),
                "reference_file": str(copied_reference),
                "recommended_output_name": output_name,
                "processing": {"sample_rate": 44100, "channels": "mono", "pitch_transpose": 0},
            })
            manifest["updated_at"] = datetime.now().isoformat(timespec="seconds")
            write_json_atomic(manifest_path, manifest)
            self._save_settings()
            self.status.set(f"تمت إضافة العملية إلى: {project_root}")
            messagebox.showinfo(APP_NAME, f"تم النسخ والتنظيم بنجاح.\n\n{project_root}")
            self._open_path(project_root)
        except Exception as exc:
            log_error(exc)
            messagebox.showerror(APP_NAME, str(exc))
            self.status.set("فشلت العملية. راجع البيانات المدخلة.")

    def _wsl_available(self) -> bool:
        try:
            result = run_hidden(["wsl.exe", "-l", "-q"])
            return result.returncode == 0 and HQ_DISTRO.lower() in result.stdout.lower()
        except (OSError, subprocess.SubprocessError):
            return False

    @staticmethod
    def _hq_online() -> bool:
        try:
            with urllib.request.urlopen(HQ_URL, timeout=1.5) as response:
                return 200 <= response.status < 500
        except (urllib.error.URLError, TimeoutError, OSError):
            return False

    def refresh_hq_status(self) -> None:
        def worker() -> None:
            if self._hq_online():
                status, details = "HQ-SVC: Ready", f"Online — {HQ_URL}"
            elif not self._wsl_available():
                status, details = "HQ-SVC: Setup required", "WSL Ubuntu is not available."
            else:
                check = run_hidden(["wsl.exe", "-d", HQ_DISTRO, "--", "bash", "-lc", "test -x ~/HQ-SVC/start_hqsvc.sh"])
                if check.returncode == 0:
                    status, details = "HQ-SVC: Offline", f"Installed — {HQ_URL}"
                else:
                    status, details = "HQ-SVC: Setup required", "Run Install / Repair HQ-SVC once."
            self.after(0, lambda: (self.hq_status.set(status), self.hq_details.set(details)))
        threading.Thread(target=worker, daemon=True).start()

    def setup_hqsvc(self) -> None:
        try:
            if not self._wsl_available():
                answer = messagebox.askyesno(
                    APP_NAME,
                    "WSL Ubuntu غير مثبت. هل تريد فتح PowerShell كمسؤول لتثبيته؟\n\nقد يتطلب الأمر إعادة تشغيل Windows.",
                )
                if answer:
                    command = "Start-Process powershell -Verb RunAs -ArgumentList '-NoExit','-Command','wsl --install -d Ubuntu'"
                    subprocess.Popen(["powershell.exe", "-NoProfile", "-Command", command])
                return

            APP_DATA.mkdir(parents=True, exist_ok=True)
            script = APP_DATA / "setup_hqsvc.sh"
            script.write_text(HQ_SETUP_SCRIPT, encoding="utf-8", newline="\n")
            converted = run_hidden(["wsl.exe", "-d", HQ_DISTRO, "--", "wslpath", "-a", str(script)])
            if converted.returncode != 0:
                raise RuntimeError(converted.stderr.strip() or "Failed to convert setup path for WSL.")
            wsl_script = converted.stdout.strip()
            subprocess.Popen(["cmd.exe", "/k", "wsl.exe", "-d", HQ_DISTRO, "--", "bash", wsl_script])
            self.hq_status.set("HQ-SVC: Installing...")
            self.hq_details.set("Complete the setup in the opened terminal window.")
        except Exception as exc:
            log_error(exc)
            messagebox.showerror(APP_NAME, str(exc))

    def start_hqsvc(self) -> None:
        if self._hq_online():
            self.open_hq_interface()
            return
        if not self._wsl_available():
            messagebox.showerror(APP_NAME, "WSL Ubuntu غير جاهز. شغّل Install / Repair HQ-SVC أولاً.")
            return
        check = run_hidden(["wsl.exe", "-d", HQ_DISTRO, "--", "bash", "-lc", "test -x ~/HQ-SVC/start_hqsvc.sh"])
        if check.returncode != 0:
            messagebox.showerror(APP_NAME, "بيئة HQ-SVC غير مجهزة. شغّل Install / Repair HQ-SVC أولاً.")
            return

        self.hq_status.set("HQ-SVC: Starting...")
        self.hq_details.set("Loading models. This may take a few minutes on first run.")
        flags = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
        subprocess.Popen(
            ["wsl.exe", "-d", HQ_DISTRO, "--", "bash", "-lc", "nohup ~/HQ-SVC/start_hqsvc.sh > ~/HQ-SVC/hqsvc.log 2>&1 &"],
            creationflags=flags,
        )

        def wait_for_server() -> None:
            for _ in range(180):
                if self._hq_online():
                    self.after(0, lambda: (self.hq_status.set("HQ-SVC: Ready"), self.hq_details.set(f"Online — {HQ_URL}"), self.open_hq_interface()))
                    return
                time.sleep(2)
            self.after(0, lambda: (self.hq_status.set("HQ-SVC: Error"), self.hq_details.set("Server did not become ready. Check the log.")))
        threading.Thread(target=wait_for_server, daemon=True).start()

    def stop_hqsvc(self) -> None:
        try:
            run_hidden(["wsl.exe", "-d", HQ_DISTRO, "--", "bash", "-lc", "~/HQ-SVC/stop_hqsvc.sh 2>/dev/null || pkill -f 'python gradio_app.py' || true"])
            self.hq_status.set("HQ-SVC: Offline")
            self.hq_details.set(f"Stopped — {HQ_URL}")
        except Exception as exc:
            log_error(exc)
            messagebox.showerror(APP_NAME, str(exc))

    def open_hq_interface(self) -> None:
        import webbrowser
        webbrowser.open(HQ_URL)

    def show_diagnostics(self) -> None:
        try:
            wsl = run_hidden(["wsl.exe", "-l", "-v"], timeout=20)
            gpu = run_hidden(["wsl.exe", "-d", HQ_DISTRO, "--", "nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"], timeout=20)
            text = f"WSL:\n{wsl.stdout or wsl.stderr}\nGPU:\n{gpu.stdout or gpu.stderr}"
            messagebox.showinfo("WSL / GPU diagnostics", text[:4000])
        except Exception as exc:
            log_error(exc)
            messagebox.showerror(APP_NAME, str(exc))

    def open_hq_workspace(self) -> None:
        for folder in ("Input", "Reference", "Output", "Approved", "Rejected", "Logs"):
            (HQ_WORKSPACE / folder).mkdir(parents=True, exist_ok=True)
        self._open_path(HQ_WORKSPACE)

    def open_log(self) -> None:
        APP_DATA.mkdir(parents=True, exist_ok=True)
        LOG_FILE.touch(exist_ok=True)
        if sys.platform == "win32":
            os.startfile(LOG_FILE)  # type: ignore[attr-defined]

    def open_current_project(self) -> None:
        self._open_path(Path(self.workspace.get()).expanduser() / safe_name(self.project.get(), "PROJECT"))

    def open_workspace(self) -> None:
        self._open_path(Path(self.workspace.get()).expanduser())

    @staticmethod
    def _open_path(path: Path) -> None:
        path.mkdir(parents=True, exist_ok=True)
        if sys.platform == "win32":
            os.startfile(path)  # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            subprocess.run(["open", str(path)], check=False)
        else:
            subprocess.run(["xdg-open", str(path)], check=False)

    def clear_form(self) -> None:
        self.project.set("")
        self.source.set("")
        self.reference.set("")
        self.section.set("CHOIR")
        self.role.set("TENOR")
        self.take.set(1)
        self.voice.set("VOICE_B")
        self.status.set("جاهز")

    def _save_settings(self) -> None:
        write_json_atomic(SETTINGS_FILE, {"workspace": self.workspace.get(), "app_version": APP_VERSION})

    def on_close(self) -> None:
        try:
            self._save_settings()
        finally:
            self.destroy()


if __name__ == "__main__":
    VocalChangerApp().mainloop()
