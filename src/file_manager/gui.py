from __future__ import annotations

import tkinter as tk
from tkinter import ttk, filedialog
from pathlib import Path
from typing import List

from .core import DirectoryEntry, DirectoryListingResult, list_directory


class FileManagerApp:
    def __init__(self, root: tk.Tk, start_path: Path | None = None) -> None:
        self.root = root
        self.root.title("Python File Manager")

        self.current_path: Path = (start_path or Path.home()).expanduser().resolve()
        self.show_hidden_var = tk.BooleanVar(value=False)
        self.entries: List[DirectoryEntry] = []

        self._build_ui()
        self._load_directory()

    def _build_ui(self) -> None:
        # Верхня панель з поточним шляхом і кнопкою вибору папки
        top_frame = ttk.Frame(self.root)
        top_frame.pack(fill=tk.X, padx=8, pady=4)

        self.path_entry = ttk.Entry(top_frame)
        self.path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

        browse_btn = ttk.Button(top_frame, text="Обрати папку", command=self._choose_directory)
        browse_btn.pack(side=tk.LEFT, padx=(4, 0))

        # Список файлів
        middle_frame = ttk.Frame(self.root)
        middle_frame.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)

        self.listbox = tk.Listbox(middle_frame, activestyle="dotbox")
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(middle_frame, orient=tk.VERTICAL, command=self.listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.listbox.config(yscrollcommand=scrollbar.set)

        self.listbox.bind("<Double-1>", self._on_item_double_click)

        # Нижня панель з чекбоксом та статусом
        bottom_frame = ttk.Frame(self.root)
        bottom_frame.pack(fill=tk.X, padx=8, pady=4)

        hidden_cb = ttk.Checkbutton(
            bottom_frame,
            text="Показувати приховані",
            variable=self.show_hidden_var,
            command=self._on_toggle_hidden,
        )
        hidden_cb.pack(side=tk.LEFT)

        self.status_label = ttk.Label(bottom_frame, text="", anchor="w")
        self.status_label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(8, 0))

        # Мінімальний розмір вікна
        self.root.minsize(600, 400)

    def _set_status(self, message: str) -> None:
        self.status_label.config(text=message)

    def _refresh_listbox(self, result: DirectoryListingResult) -> None:
        self.listbox.delete(0, tk.END)
        self.entries = result.entries

        # Додамо запис для переходу на рівень вище
        self.listbox.insert(tk.END, ".. (батьківська директорія)")

        for entry in self.entries:
            prefix = "[DIR] " if entry.is_dir else "      "
            self.listbox.insert(tk.END, f"{prefix}{entry.name}")

        if result.errors:
            self._set_status("; ".join(result.errors))
        else:
            self._set_status(f"{len(self.entries)} елемент(и)")

    def _load_directory(self) -> None:
        self.path_entry.delete(0, tk.END)
        self.path_entry.insert(0, str(self.current_path))

        result = list_directory(self.current_path, include_hidden=self.show_hidden_var.get())
        self._refresh_listbox(result)

    def _choose_directory(self) -> None:
        selected = filedialog.askdirectory(initialdir=str(self.current_path))
        if selected:
            self.current_path = Path(selected).expanduser().resolve()
            self._load_directory()

    def _on_toggle_hidden(self) -> None:
        self._load_directory()

    def _on_item_double_click(self, event: tk.Event) -> None:  # type: ignore[override]
        selection = self.listbox.curselection()
        if not selection:
            return

        index = selection[0]
        if index == 0:
            # Перехід до батьківської директорії
            parent = self.current_path.parent
            if parent != self.current_path:
                self.current_path = parent
                self._load_directory()
            return

        entry = self.entries[index - 1]
        if entry.is_dir:
            self.current_path = entry.path
            self._load_directory()


__all__ = ["FileManagerApp"]

