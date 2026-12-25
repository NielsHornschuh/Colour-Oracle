"""Schaalt de interface mee met de schermschaling van Windows, zodat tekst scherp blijft."""

import ctypes
import sys

SCREEN_MARGIN = 80     # ruimte voor de titelbalk en de taakbalk
MIN_SCALE = 0.75       # kleiner wordt de tekst onleesbaar

_scale = 1.0


def px(value):
    """Reken een maat bij 100% schaling om naar pixels op dit scherm."""
    return round(value * _scale)


def enable_dpi_awareness():
    """Vertel Windows dat het spel zelf schaalt. Roep dit aan voordat het venster ontstaat."""
    if sys.platform != "win32":
        return
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):
        pass   # oude Windows-versie: het venster is dan hooguit wat onscherp


def setup(root, base_height):
    """Bepaal de schaal. Maten (px) en lettergroottes (punten) volgen dezelfde schaal."""
    global _scale
    _scale = 1.0
    if sys.platform != "win32":
        return   # macOS en Linux schalen zelf
    wanted = root.winfo_fpixels("1i") / 96
    # Op een klein scherm met een hoge schaling moet het hele venster blijven passen
    fits = (root.winfo_screenheight() - SCREEN_MARGIN) / base_height
    _scale = max(MIN_SCALE, min(wanted, fits))
    root.tk.call("tk", "scaling", _scale * 96 / 72)
