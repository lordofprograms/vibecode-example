from __future__ import annotations

import os
import sys
import ctypes
from dataclasses import dataclass
from pathlib import Path
from typing import List


@dataclass
class DirectoryEntry:
    """Опис одного елемента директорії."""

    name: str
    path: Path
    is_dir: bool
    size: int | None
    modified_ts: float | None


@dataclass
class DirectoryListingResult:
    """Результат переліку директорії."""

    path: Path
    entries: List[DirectoryEntry]
    errors: List[str]


def _is_hidden_posix(path: Path) -> bool:
    return path.name.startswith(".")


def _is_hidden_windows(path: Path) -> bool:
    # Спочатку проста перевірка імені
    if path.name.startswith("."):
        return True

    FILE_ATTRIBUTE_HIDDEN = 0x2

    try:
        attrs = ctypes.windll.kernel32.GetFileAttributesW(str(path))
        if attrs == -1:
            return False
        return bool(attrs & FILE_ATTRIBUTE_HIDDEN)
    except Exception:
        # Якщо щось пішло не так, не вважаємо файл прихованим, окрім крапки в імені
        return False


def is_hidden(path: Path) -> bool:
    """Визначає, чи є файл/папка прихованими, з урахуванням платформи."""

    if os.name == "nt":
        return _is_hidden_windows(path)
    return _is_hidden_posix(path)


def list_directory(path: Path | str, include_hidden: bool = False) -> DirectoryListingResult:
    """Повертає вміст директорії з можливістю фільтрації прихованих файлів."""

    p = Path(path).expanduser().resolve()
    entries: List[DirectoryEntry] = []
    errors: List[str] = []

    try:
        for child in p.iterdir():
            try:
                if not include_hidden and is_hidden(child):
                    continue

                try:
                    stat = child.stat()
                    size = stat.st_size if child.is_file() else None
                    mtime = stat.st_mtime
                except PermissionError:
                    size = None
                    mtime = None
                    errors.append(f"Немає доступу до атрибутів: {child}")

                entry = DirectoryEntry(
                    name=child.name,
                    path=child,
                    is_dir=child.is_dir(),
                    size=size,
                    modified_ts=mtime,
                )
                entries.append(entry)
            except PermissionError:
                errors.append(f"Немає доступу до: {child}")
            except FileNotFoundError:
                errors.append(f"Елемент зник: {child}")
    except PermissionError:
        errors.append(f"Немає доступу до директорії: {p}")
    except FileNotFoundError:
        errors.append(f"Директорію не знайдено: {p}")

    # Сортуємо: спочатку папки, потім файли, усередині — за ім'ям
    entries.sort(key=lambda e: (not e.is_dir, e.name.lower()))

    return DirectoryListingResult(path=p, entries=entries, errors=errors)


__all__ = ["DirectoryEntry", "DirectoryListingResult", "is_hidden", "list_directory"]

