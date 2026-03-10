from __future__ import annotations

import sys
from pathlib import Path
import tkinter as tk

from file_manager.gui import FileManagerApp


def main() -> None:
    if len(sys.argv) > 1:
        start_path = Path(sys.argv[1])
    else:
        start_path = Path.home()

    root = tk.Tk()
    FileManagerApp(root, start_path=start_path)
    root.mainloop()


if __name__ == "__main__":
    main()

