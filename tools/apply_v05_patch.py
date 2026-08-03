from __future__ import annotations

from pathlib import Path

APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


def replace_once(text: str, old: str, new: str) -> str:
    if old not in text:
        raise RuntimeError(f"Required V05 patch target was not found:\n{old[:180]}")
    return text.replace(old, new, 1)


def main() -> None:
    text = APP_PATH.read_text(encoding="utf-8")

    text = replace_once(text, 'APP_VERSION = "V04"', 'APP_VERSION = "V05"')
    text = replace_once(
        text,
        'import urllib.request\nfrom datetime import datetime',
        'import urllib.request\nimport webbrowser\nfrom datetime import datetime',
    )
    text = replace_once(
        text,
        'from tkinter import filedialog, messagebox, ttk\n',
        'from tkinter import filedialog, messagebox, ttk\n\nfrom updater import (\n'
        '    download_verified_release,\n'
        '    fetch_latest_release,\n'
        '    schedule_replace_and_restart,\n'
        ')\n',
    )

    text = replace_once(
        text,
        'HQ_URL = "http://127.0.0.1:7861"',
        'HQ_URL = "http://127.0.0.1:7861"\n'
        'SEED_URL = "http://127.0.0.1:7860"\n'
        'SEED_ROOT = Path(r"H:\\AI-Audio\\SeedVC")\n'
        'SEED_PYTHON = SEED_ROOT / ".venv" / "Scripts" / "python.exe"\n'
        'SEED_APP = SEED_ROOT / "app_svc.py"\n'
        'SEED_LOG = APP_DATA / "seedvc.log" if "APP_DATA" in globals() else Path.home() / "seedvc.log"',
    )
    # Move SEED_LOG assignment after APP_DATA exists.
    text = text.replace(
        'SEED_LOG = APP_DATA / "seedvc.log" if "APP_DATA" in globals() else Path.home() / "seedvc.log"\n',
        '',
        1,
    )
    text = replace_once(
        text,
        'LOG_FILE = APP_DATA / "app.log"',
        'LOG_FILE = APP_DATA / "app.log"\nSEED_LOG = APP_DATA / "seedvc.log"',
    )

    text = replace_once(
        text,
        '        self.title(f"{APP_NAME} {APP_VERSION}")\n',
        '        self.title(f"{APP_NAME} {APP_VERSION}")\n'
        '        self._apply_icon()\n',
    )
    text = replace_once(
        text,
        '        self.hq_details = tk.StringVar(value=f"Local URL: {HQ_URL}")\n',
        '        self.hq_details = tk.StringVar(value=f"Local URL: {HQ_URL}")\n'
        '        self.seed_status = tk.StringVar(value="Seed-VC: Checking...")\n'
        '        self.seed_details = tk.StringVar(value=f"Local URL: {SEED_URL}")\n'
        '        self.update_status = tk.StringVar(value="Updates: not checked")\n',
    )
    text = replace_once(
        text,
        '        self.after(400, self.refresh_hq_status)\n',
        '        self.after(400, self.refresh_hq_status)\n'
        '        self.after(550, self.refresh_seed_status)\n'
        '        self.after(1800, lambda: self.check_for_updates(silent=True))\n',
    )

    header_old = '''        ttk.Label(header, text=APP_NAME, font=("Segoe UI", 18, "bold")).pack(side="left")
        ttk.Label(header, text=APP_VERSION).pack(side="right")
'''
    header_new = '''        ttk.Label(header, text=APP_NAME, font=("Segoe UI", 18, "bold")).pack(side="left")
        ttk.Label(header, text=APP_VERSION).pack(side="right")
        ttk.Button(header, text="Check Updates", command=self.check_for_updates).pack(side="right", padx=(0, 12))
'''
    text = replace_once(text, header_old, header_new)

    tabs_old = '''        project_tab = ttk.Frame(notebook, padding=16)
        hq_tab = ttk.Frame(notebook, padding=16)
        notebook.add(project_tab, text="Project Intake")
        notebook.add(hq_tab, text="HQ-SVC Engine")

        self._build_project_tab(project_tab)
        self._build_hq_tab(hq_tab)
'''
    tabs_new = '''        project_tab = ttk.Frame(notebook, padding=16)
        seed_tab = ttk.Frame(notebook, padding=16)
        hq_tab = ttk.Frame(notebook, padding=16)
        notebook.add(project_tab, text="Project Intake")
        notebook.add(seed_tab, text="Seed-VC Engine")
        notebook.add(hq_tab, text="HQ-SVC Engine")

        self._build_project_tab(project_tab)
        self._build_seed_tab(seed_tab)
        self._build_hq_tab(hq_tab)
'''
    text = replace_once(text, tabs_old, tabs_new)

    build_seed = '''    def _build_seed_tab(self, root: ttk.Frame) -> None:
        root.columnconfigure(0, weight=1)
        status_box = ttk.LabelFrame(root, text="Engine status", padding=16)
        status_box.grid(row=0, column=0, sticky="ew")
        ttk.Label(status_box, textvariable=self.seed_status, font=("Segoe UI", 15, "bold")).pack(anchor="w")
        ttk.Label(status_box, textvariable=self.seed_details).pack(anchor="w", pady=(5, 0))

        actions = ttk.LabelFrame(root, text="Controls", padding=16)
        actions.grid(row=1, column=0, sticky="ew", pady=14)
        ttk.Button(actions, text="Start and Open", command=self.start_seedvc).pack(side="left")
        ttk.Button(actions, text="Open Interface", command=lambda: webbrowser.open(SEED_URL)).pack(side="left", padx=8)
        ttk.Button(actions, text="Stop Engine", command=self.stop_seedvc).pack(side="left")
        ttk.Button(actions, text="Refresh", command=self.refresh_seed_status).pack(side="left", padx=8)

        install = ttk.LabelFrame(root, text="Detected installation", padding=16)
        install.grid(row=2, column=0, sticky="ew")
        ttk.Label(install, text=str(SEED_ROOT), font=("Consolas", 10)).pack(anchor="w")
        ttk.Label(
            install,
            text="Uses the existing Python environment and app_svc.py. No reinstallation is performed.",
            wraplength=740,
        ).pack(anchor="w", pady=(8, 0))
        ttk.Button(install, text="Open Seed-VC Folder", command=lambda: self._open_path(SEED_ROOT)).pack(anchor="w", pady=(10, 0))

        diagnostics = ttk.Frame(root)
        diagnostics.grid(row=3, column=0, sticky="ew", pady=14)
        ttk.Button(diagnostics, text="View Seed-VC Log", command=self.open_seed_log).pack(side="left")
        ttk.Label(diagnostics, textvariable=self.update_status).pack(side="left", padx=14)

'''
    text = replace_once(text, '    def _build_hq_tab(self, root: ttk.Frame) -> None:\n', build_seed + '    def _build_hq_tab(self, root: ttk.Frame) -> None:\n')

    icon_method = '''    def _apply_icon(self) -> None:
        try:
            base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
            icon = base / "VocalChanger.ico"
            if icon.is_file():
                self.iconbitmap(default=str(icon))
        except (OSError, tk.TclError):
            pass

'''
    text = replace_once(text, '    def _build_ui(self) -> None:\n', icon_method + '    def _build_ui(self) -> None:\n')

    seed_methods = '''    @staticmethod
    def _seed_online() -> bool:
        try:
            with urllib.request.urlopen(SEED_URL, timeout=1.5) as response:
                return 200 <= response.status < 500
        except (urllib.error.URLError, TimeoutError, OSError):
            return False

    @staticmethod
    def _seed_installed() -> bool:
        return SEED_PYTHON.is_file() and SEED_APP.is_file()

    def refresh_seed_status(self) -> None:
        def worker() -> None:
            if self._seed_online():
                status, details = "Seed-VC: Ready", f"Online — {SEED_URL}"
            elif self._seed_installed():
                status, details = "Seed-VC: Offline", f"Installed — {SEED_ROOT}"
            else:
                status, details = "Seed-VC: Setup required", f"Missing installation — {SEED_ROOT}"
            self.after(0, lambda: (self.seed_status.set(status), self.seed_details.set(details)))
        threading.Thread(target=worker, daemon=True).start()

    def start_seedvc(self) -> None:
        if self._seed_online():
            webbrowser.open(SEED_URL)
            return
        if not self._seed_installed():
            messagebox.showerror(APP_NAME, f"Seed-VC was not found at:\n{SEED_ROOT}")
            return

        APP_DATA.mkdir(parents=True, exist_ok=True)
        self.seed_status.set("Seed-VC: Starting...")
        self.seed_details.set("Loading the model. First start may take several minutes.")
        flags = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
        log_handle = SEED_LOG.open("ab")
        subprocess.Popen(
            [str(SEED_PYTHON), str(SEED_APP), "--fp16", "True"],
            cwd=str(SEED_ROOT),
            stdout=log_handle,
            stderr=subprocess.STDOUT,
            creationflags=flags,
        )
        log_handle.close()

        def wait_for_server() -> None:
            for _ in range(180):
                if self._seed_online():
                    self.after(0, lambda: (
                        self.seed_status.set("Seed-VC: Ready"),
                        self.seed_details.set(f"Online — {SEED_URL}"),
                        webbrowser.open(SEED_URL),
                    ))
                    return
                time.sleep(2)
            self.after(0, lambda: (
                self.seed_status.set("Seed-VC: Error"),
                self.seed_details.set("Server did not become ready. Open the Seed-VC log."),
            ))
        threading.Thread(target=wait_for_server, daemon=True).start()

    def stop_seedvc(self) -> None:
        command = (
            "$items = Get-CimInstance Win32_Process | Where-Object { "
            "$_.CommandLine -and $_.CommandLine -match 'SeedVC.*app_svc.py' }; "
            "$items | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"
        )
        run_hidden(["powershell.exe", "-NoProfile", "-Command", command], timeout=25)
        self.seed_status.set("Seed-VC: Offline")
        self.seed_details.set(f"Stopped — {SEED_URL}")

    def open_seed_log(self) -> None:
        APP_DATA.mkdir(parents=True, exist_ok=True)
        SEED_LOG.touch(exist_ok=True)
        if sys.platform == "win32":
            os.startfile(SEED_LOG)  # type: ignore[attr-defined]

    def check_for_updates(self, silent: bool = False) -> None:
        self.update_status.set("Updates: checking...")

        def worker() -> None:
            try:
                release = fetch_latest_release(APP_VERSION)
            except Exception as exc:
                log_error(exc)
                self.after(0, lambda: self.update_status.set("Updates: check failed"))
                if not silent:
                    self.after(0, lambda: messagebox.showerror(APP_NAME, f"Update check failed:\n{exc}"))
                return

            if release is None:
                self.after(0, lambda: self.update_status.set("Updates: current"))
                if not silent:
                    self.after(0, lambda: messagebox.showinfo(APP_NAME, "You already have the latest version."))
                return

            def prompt() -> None:
                self.update_status.set(f"Update available: {release.version}")
                accepted = messagebox.askyesno(
                    APP_NAME,
                    f"A new version is available: {release.version}\n\n"
                    "Download, verify, install, and restart automatically?",
                )
                if accepted:
                    self._install_update(release)
            self.after(0, prompt)

        threading.Thread(target=worker, daemon=True).start()

    def _install_update(self, release) -> None:
        self.update_status.set(f"Downloading {release.version}...")

        def worker() -> None:
            try:
                downloaded = download_verified_release(release)
                schedule_replace_and_restart(downloaded)
            except Exception as exc:
                log_error(exc)
                self.after(0, lambda: (
                    self.update_status.set("Updates: installation failed"),
                    messagebox.showerror(APP_NAME, f"Update installation failed:\n{exc}"),
                ))
                return
            self.after(0, self.destroy)

        threading.Thread(target=worker, daemon=True).start()

'''
    text = replace_once(text, '    def _wsl_available(self) -> bool:\n', seed_methods + '    def _wsl_available(self) -> bool:\n')

    # Avoid a local import now that webbrowser is global.
    text = text.replace('    def open_hq_interface(self) -> None:\n        import webbrowser\n        webbrowser.open(HQ_URL)\n', '    def open_hq_interface(self) -> None:\n        webbrowser.open(HQ_URL)\n')

    APP_PATH.write_text(text, encoding="utf-8", newline="\n")
    print(f"Applied V05 patch to {APP_PATH}")


if __name__ == "__main__":
    main()
