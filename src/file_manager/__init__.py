"""
Кросплатформенний файловий менеджер.

Містить ядро роботи з файловою системою (`core`) та простий GUI (`gui`).
"""

from .core import DirectoryEntry, DirectoryListingResult, list_directory

__all__ = ["DirectoryEntry", "DirectoryListingResult", "list_directory"]
