"""Het icoon van het venster en de taakbalk: een ouroboros in de vier kleuren van het spel."""

import ctypes
import sys
import tkinter as tk
from pathlib import Path

ASSETS = Path(__file__).parent / "assets"
APP_ID = "ColourOracle.Game"


def separate_from_python():
    """Geef het spel een eigen plek op de taakbalk. Roep dit aan voordat het venster ontstaat.

    Zonder eigen ID groepeert Windows het venster bij Python en toont het dat icoon.
    """
    if sys.platform != "win32":
        return
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)
    except (AttributeError, OSError):
        pass


def set_icon(root):
    """Zet het icoon op het venster. Ontbreekt het bestand, dan start het spel gewoon."""
    try:
        if sys.platform == "win32":
            # Een .ico bevat per formaat een eigen, scherpe versie
            root.iconbitmap(default=str(ASSETS / "icon.ico"))
        else:
            root.iconphoto(True, tk.PhotoImage(master=root, file=str(ASSETS / "icon.png")))
    except tk.TclError:
        pass
