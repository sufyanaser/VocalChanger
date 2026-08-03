from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import traceback
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

APP_NAME = "NAS VocalChanger"
APP_VERSION = "V02"
SUPPORTED_AUDIO = {".wav", ".flac", ".mp3", ".m4a", ".aiff", ".aif"}
AUDIO_TYPES = [("Audio files", "*.wav *.flac *.mp3 *.m4a *.aiff *.aif"), ("All files", "*.*")]
APP_DATA = Path(os.getenv("APPDATA", Path.home())) / APP_NAME
SETTINGS_FILE = APP_DATA / "settings.json"
LOG_FILE = APP_DATA / "app.log"
DEFAULT_WORKSPACE = Path.home() / "Documents" / APP_NAME / "Projects"
PROJECT_FOLDERS = ("Input", "Reference", "Output", "Approved", "Rejected", "Logs", "Config")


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


class VocalChangerApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        settings = read_json(SETTINGS_FILE, {})
        workspace = settings.get("workspace") or str(DEFAULT_WORKSPACE)

        self.title(f"{APP_NAME} {APP_VERSION}")
        self.geometry("790x560")
        self.minsize(740, 520)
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

        self._build_ui()
        self._update_preview()

    def _build_ui(self) -> None:
        root = ttk.Frame(self, padding=18)
        root.pack(fill="both", expand=True)
        root.columnconfigure(1, weight=1)

        ttk.Label(root, text=APP_NAME, font=("Segoe UI", 18, "bold")).grid(row=0, column=0, sticky="w")
        ttk.Label(root, text=APP_VERSION).grid(row=0, column=2, sticky="e")
        ttk.Label(root, text="تنظيم ملفات التحويل الصوتي وتجهيز مشروع Seed-VC", foreground="#555555").grid(
            row=1, column=0, columnspan=3, sticky="w", pady=(2, 14)
        )

        self._path_row(root, 2, "Workspace", self.workspace, self._browse_workspace)
        ttk.Label(root, text="Project name").grid(row=3, column=0, sticky="w", pady=6)
        ttk.Entry(root, textvariable=self.project).grid(row=3, column=1, columnspan=2, sticky="ew", pady=6)
        self._path_row(root, 4, "Source vocal", self.source, self._browse_source)
        self._path_row(root, 5, "Reference voice", self.reference, self._browse_reference)

        options = ttk.LabelFrame(root, text="File context", padding=12)
        options.grid(row=6, column=0, columnspan=3, sticky="ew", pady=(14, 10))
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
        preview_box.grid(row=7, column=0, columnspan=3, sticky="ew", pady=10)
        self.preview = ttk.Label(preview_box, text="—", font=("Consolas", 10))
        self.preview.pack(anchor="w")

        for variable in (self.project, self.section, self.role, self.take, self.voice):
            variable.trace_add("write", lambda *_: self._update_preview())

        actions = ttk.Frame(root)
        actions.grid(row=8, column=0, columnspan=3, sticky="ew", pady=(12, 4))
        ttk.Button(actions, text="Create project and copy files", command=self.create_project).pack(side="left")
        ttk.Button(actions, text="Open project", command=self.open_current_project).pack(side="left", padx=8)
        ttk.Button(actions, text="Open workspace", command=self.open_workspace).pack(side="left")
        ttk.Button(actions, text="Clear", command=self.clear_form).pack(side="right")

        ttk.Separator(root).grid(row=9, column=0, columnspan=3, sticky="ew", pady=14)
        ttk.Label(root, textvariable=self.status).grid(row=10, column=0, columnspan=3, sticky="w")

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
        source_name = f"SRC_{section}_{role}_T{take:02d}"
        reference_name = f"REF_{voice}"
        output_name = f"SVC_{section}_{role}_T{take:02d}_{voice}.wav"
        return project, source_name, reference_name, output_name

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
                "schema_version": 2,
                "project": project_name,
                "created_at": datetime.now().isoformat(timespec="seconds"),
                "items": [],
            })
            item = {
                "id": datetime.now().strftime("%Y%m%d-%H%M%S-%f"),
                "added_at": datetime.now().isoformat(timespec="seconds"),
                "section": self.section.get(),
                "role": self.role.get(),
                "take": max(1, int(self.take.get())),
                "target_voice": self.voice.get(),
                "source_file": str(copied_source),
                "reference_file": str(copied_reference),
                "recommended_output_name": output_name,
                "processing": {"sample_rate": 44100, "channels": "mono", "pitch_transpose": 0, "fp16": True},
            }
            manifest.setdefault("items", []).append(item)
            manifest["updated_at"] = datetime.now().isoformat(timespec="seconds")
            write_json_atomic(manifest_path, manifest)

            readme = project_root / "README.txt"
            if not readme.exists():
                readme.write_text(
                    "1. Input: Source Audio.\n2. Reference: Reference Voice.\n3. Output: generated files.\n"
                    "4. Approved: accepted results.\n5. Rejected: failed results.\n",
                    encoding="utf-8",
                )

            self._save_settings()
            self.status.set(f"تمت إضافة العملية إلى: {project_root}")
            messagebox.showinfo(APP_NAME, f"تم النسخ والتنظيم بنجاح.\n\n{project_root}")
            self._open_path(project_root)
        except Exception as exc:
            log_error(exc)
            messagebox.showerror(APP_NAME, str(exc))
            self.status.set("فشلت العملية. راجع البيانات المدخلة.")

    def open_current_project(self) -> None:
        project_name = safe_name(self.project.get(), "PROJECT")
        self._open_path(Path(self.workspace.get()).expanduser() / project_name)

    def open_workspace(self) -> None:
        path = Path(self.workspace.get()).expanduser()
        path.mkdir(parents=True, exist_ok=True)
        self._open_path(path)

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
