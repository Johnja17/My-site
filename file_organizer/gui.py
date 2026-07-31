from __future__ import annotations

import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, scrolledtext, ttk

from .core import SizeThresholds, organize_folder


class FileOrganizerApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Organizador de Archivos")
        self.geometry("640x520")
        self.minsize(560, 440)

        self.folder_var = tk.StringVar(value="Ninguna carpeta seleccionada")
        self.by_type_var = tk.BooleanVar(value=True)
        self.by_size_var = tk.BooleanVar(value=True)
        self.small_var = tk.DoubleVar(value=10)
        self.medium_var = tk.DoubleVar(value=100)
        self.dry_run_var = tk.BooleanVar(value=False)

        self._selected_folder: Path | None = None
        self._build_ui()

    def _build_ui(self) -> None:
        pad = {"padx": 10, "pady": 6}

        top = ttk.Frame(self)
        top.pack(fill="x", **pad)
        ttk.Button(top, text="Seleccionar carpeta...", command=self._choose_folder).pack(side="left")
        ttk.Label(top, textvariable=self.folder_var, foreground="#555").pack(side="left", padx=10)

        options = ttk.LabelFrame(self, text="Organizar por")
        options.pack(fill="x", **pad)
        ttk.Checkbutton(options, text="Tipo de archivo", variable=self.by_type_var).pack(anchor="w", padx=10, pady=2)
        ttk.Checkbutton(options, text="Tamaño", variable=self.by_size_var).pack(anchor="w", padx=10, pady=2)

        sizes = ttk.LabelFrame(self, text="Umbrales de tamaño (MB)")
        sizes.pack(fill="x", **pad)
        row = ttk.Frame(sizes)
        row.pack(fill="x", padx=10, pady=4)
        ttk.Label(row, text="Pequeño ≤").pack(side="left")
        ttk.Spinbox(row, from_=1, to=10000, textvariable=self.small_var, width=8).pack(side="left", padx=5)
        ttk.Label(row, text="Mediano ≤").pack(side="left")
        ttk.Spinbox(row, from_=1, to=100000, textvariable=self.medium_var, width=8).pack(side="left", padx=5)
        ttk.Label(row, text="(el resto se clasifica como Grande)").pack(side="left", padx=5)

        ttk.Checkbutton(
            self, text="Simular sin mover archivos (vista previa)", variable=self.dry_run_var
        ).pack(anchor="w", padx=20)

        action = ttk.Frame(self)
        action.pack(fill="x", **pad)
        self.run_button = ttk.Button(action, text="Organizar", command=self._run)
        self.run_button.pack(side="left")

        self.log = scrolledtext.ScrolledText(self, state="disabled", height=16)
        self.log.pack(fill="both", expand=True, **pad)

    def _choose_folder(self) -> None:
        chosen = filedialog.askdirectory(title="Selecciona la carpeta a organizar")
        if chosen:
            self._selected_folder = Path(chosen)
            self.folder_var.set(chosen)

    def _log(self, message: str) -> None:
        self.log.configure(state="normal")
        self.log.insert("end", message + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def _run(self) -> None:
        if self._selected_folder is None:
            messagebox.showwarning("Falta carpeta", "Primero selecciona una carpeta.")
            return
        if not self.by_type_var.get() and not self.by_size_var.get():
            messagebox.showwarning("Sin criterio", "Selecciona al menos un criterio de organización.")
            return

        self.run_button.configure(state="disabled")
        self.log.configure(state="normal")
        self.log.delete("1.0", "end")
        self.log.configure(state="disabled")

        thresholds = SizeThresholds(small_max_mb=self.small_var.get(), medium_max_mb=self.medium_var.get())
        folder = self._selected_folder
        by_type = self.by_type_var.get()
        by_size = self.by_size_var.get()
        dry_run = self.dry_run_var.get()

        def work() -> None:
            result = organize_folder(
                folder,
                by_type=by_type,
                by_size=by_size,
                thresholds=thresholds,
                dry_run=dry_run,
                log=lambda m: self.after(0, self._log, m),
            )
            action = "simulados" if dry_run else "movidos"
            summary = f"\nListo. {len(result.moved)} archivo(s) {action}, {len(result.errors)} error(es)."
            self.after(0, self._log, summary)
            self.after(0, lambda: self.run_button.configure(state="normal"))

        threading.Thread(target=work, daemon=True).start()


def main() -> None:
    app = FileOrganizerApp()
    app.mainloop()


if __name__ == "__main__":
    main()
