from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

APP_NAME = "NAS VocalChanger"
DEFAULT_WORKSPACE = Path(r"H:\AI-Audio\VocalChanger\Projects")
AUDIO_TYPES = [("Audio files", "*.wav *.flac *.mp3 *.m4a *.aiff *.aif"), ("All files", "*.*")]


def safe_name(value: str, fallback: str = "UNTITLED") -> str:
    value = value.strip().upper()
    value = re.sub(r"[^A-Z0-9_-]+", "_", value)
    value = re.sub(r"_+", "_", value).strip("_")
    return value or fallback


def copy_with_context(source: Path, destination_dir: Path, stem: str) -> Path:
    destination_dir.mkdir(parents=True, exist_ok=True)
    destination = destination_dir / f"{stem}{source.suffix.lower()}"
    counter = 2
    while destination.exists():
        destination = destination_dir / f"{stem}_V{counter:02d}{source.suffix.lower()}"
        counter += 1
    shutil.copy2(source, destination)
    return destination


class VocalChangerApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title(APP_NAME)
        self.geometry("760x540")
        self.minsize(720, 500)

        self.workspace = tk.StringVar(value=str(DEFAULT_WORKSPACE))
        self.project = tk.StringVar()
        self.source = tk.StringVar()
        self.reference = tk.StringVar()
        self.section = tk.StringVar(value="CHOIR")
        self.role = tk.StringVar(value="TENOR")
        self.take = tk.IntVar(value=1)
        self.voice = tk.StringVar(value="VOICE_B")
        self.status = tk.StringVar(value="جاهز")

        self._build_ui()

    def _build_ui(self) -> None:
        root = ttk.Frame(self, padding=18)
        root.pack(fill="both", expand=True)
        root.columnconfigure(1, weight=1)

        ttk.Label(root, text=APP_NAME, font=("Segoe UI", 18, "bold")).grid(
            row=0, column=0, columnspan=3, sticky="w", pady=(0, 16)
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

        ttk.Label(options, text="Section").grid(row=0, column=0, sticky="w")
        ttk.Combobox(options, textvariable=self.section, state="readonly", values=(
            "CHOIR", "LEAD", "DOUBLE", "HARMONY", "ADLIB"
        )).grid(row=1, column=0, sticky="ew", padx=(0, 8))

        ttk.Label(options, text="Role").grid(row=0, column=1, sticky="w")
        ttk.Combobox(options, textvariable=self.role, state="readonly", values=(
            "SOPRANO", "ALTO", "TENOR", "BARITONE", "BASS", "UNISON"
        )).grid(row=1, column=1, sticky="ew", padx=8)

        ttk.Label(options, text="Take").grid(row=0, column=2, sticky="w")
        ttk.Spinbox(options, textvariable=self.take, from_=1, to=99, width=8).grid(
            row=1, column=2, sticky="ew", padx=8
        )

        ttk.Label(options, text="Target voice").grid(row=0, column=3, sticky="w")
        ttk.Combobox(options, textvariable=self.voice, values=(
            "VOICE_B", "VOICE_C", "VOICE_D", "WARM_MALE", "BRIGHT_MALE", "DEEP_MALE"
        )).grid(row=1, column=3, sticky="ew", padx=(8, 0))

        preview_box = ttk.LabelFrame(root, text="Generated names", padding=12)
        preview_box.grid(row=6, column=0, columnspan=3, sticky="ew", pady=10)
        self.preview = ttk.Label(preview_box, text="—", font=("Consolas", 10))
        self.preview.pack(anchor="w")

        for variable in (self.project, self.section, self.role, self.take, self.voice):
            variable.trace_add("write", lambda *_: self._update_preview())
        self._update_preview()

        actions = ttk.Frame(root)
        actions.grid(row=7, column=0, columnspan=3, sticky="ew", pady=(12, 4))
        ttk.Button(actions, text="Create project and copy files", command=self.create_project).pack(
            side="left"
        )
        ttk.Button(actions, text="Open workspace", command=self.open_workspace).pack(
            side="left", padx=8
        )
        ttk.Button(actions, text="Clear", command=self.clear_form).pack(side="left")

        ttk.Separator(root).grid(row=8, column=0, columnspan=3, sticky="ew", pady=14)
        ttk.Label(root, textvariable=self.status).grid(row=9, column=0, columnspan=3, sticky="w")

    def _path_row(self, parent: ttk.Frame, row: int, title: str, variable: tk.StringVar, command) -> None:
        ttk.Label(parent, text=title).grid(row=row, column=0, sticky="w", pady=6)
        ttk.Entry(parent, textvariable=variable).grid(row=row, column=1, sticky="ew", pady=6)
        ttk.Button(parent, text="Browse", command=command).grid(row=row, column=2, padx=(8, 0), pady=6)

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

    def _names(self) -> tuple[str, str, str]:
        project = safe_name(self.project.get(), "PROJECT")
        context = "_".join((
            safe_name(self.section.get()), safe_name(self.role.get()), f"T{max(1, self.take.get()):02d}"
        ))
        voice = safe_name(self.voice.get(), "VOICE_B")
        return project, f"SRC_{context}", f"REF_{voice}"

    def _update_preview(self) -> None:
        project, source_name, reference_name = self._names()
        self.preview.config(text=f"{project} / Input/{source_name} | Reference/{reference_name}")

    def create_project(self) -> None:
        source = Path(self.source.get())
        reference = Path(self.reference.get())
        workspace = Path(self.workspace.get())

        if not self.project.get().strip():
            messagebox.showerror(APP_NAME, "اكتب اسم المشروع.")
            return
        if not source.is_file():
            messagebox.showerror(APP_NAME, "حدد ملف Source Vocal صحيحاً.")
            return
        if not reference.is_file():
            messagebox.showerror(APP_NAME, "حدد ملف Reference Voice صحيحاً.")
            return

        project_name, source_name, reference_name = self._names()
        project_root = workspace / project_name
        folders = {
            "input": project_root / "Input",
            "reference": project_root / "Reference",
            "output": project_root / "Output",
            "approved": project_root / "Approved",
            "rejected": project_root / "Rejected",
            "logs": project_root / "Logs",
            "config": project_root / "Config",
        }
        for folder in folders.values():
            folder.mkdir(parents=True, exist_ok=True)

        copied_source = copy_with_context(source, folders["input"], source_name)
        copied_reference = copy_with_context(reference, folders["reference"], reference_name)

        metadata = {
            "project": project_name,
            "created_at": datetime.now().isoformat(timespec="seconds"),
            "section": self.section.get(),
            "role": self.role.get(),
            "take": self.take.get(),
            "target_voice": self.voice.get(),
            "source_file": str(copied_source),
            "reference_file": str(copied_reference),
            "recommended_output_name": f"SVC_{source_name}_{safe_name(self.voice.get())}.wav",
            "processing": {
                "sample_rate": 44100,
                "channels": "mono",
                "pitch_transpose": 0,
                "fp16": True,
            },
        }
        (folders["config"] / "project.json").write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        (project_root / "README.txt").write_text(
            "1. Use the file in Input as Source Audio.\n"
            "2. Use the file in Reference as Reference Audio.\n"
            "3. Save generated files in Output.\n"
            "4. Move accepted results to Approved and failed results to Rejected.\n",
            encoding="utf-8",
        )

        self.status.set(f"تم إنشاء المشروع: {project_root}")
        messagebox.showinfo(APP_NAME, f"تم النسخ والتنظيم بنجاح.\n\n{project_root}")
        self._open_path(project_root)

    def open_workspace(self) -> None:
        path = Path(self.workspace.get())
        path.mkdir(parents=True, exist_ok=True)
        self._open_path(path)

    @staticmethod
    def _open_path(path: Path) -> None:
        if sys.platform == "win32":
            subprocess.run(["explorer", str(path)], check=False)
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


if __name__ == "__main__":
    VocalChangerApp().mainloop()
