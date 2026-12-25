"""Herbruikbare knoppen. Ze werken met de muis en met Tab, Enter en spatie."""

import tkinter as tk

from colour_oracle.config import CREATOR_NAME, MODES, REWARD
from colour_oracle.i18n import get_language, mode_name, tr
from colour_oracle.ui.scaling import px
from colour_oracle.ui.theme import ACCENT, BG, FG, FONT, GOLD, MUTED, PANEL2


class FlatButton(tk.Label):
    """Een vlakke knop.

    Dit is een Label en geen tk.Button, omdat macOS de achtergrondkleur van een
    tk.Button negeert. De rand wordt zichtbaar zodra de knop de focus heeft.
    """

    def __init__(self, master, command, text="", bg=PANEL2, fg=MUTED, hover=None,
                 size=10, bold=True, padx=16, pady=6):
        super().__init__(
            master, text=text, bg=bg, fg=fg, font=(FONT, size, "bold" if bold else "normal"),
            padx=px(padx), pady=px(pady), cursor="hand2", takefocus=1,
            highlightthickness=px(2), highlightbackground=master.cget("bg"), highlightcolor=FG,
        )
        self.command = command
        self.normal_bg = bg
        self.hover_bg = hover or bg
        self.bind("<Button-1>", self._invoke)
        self.bind("<Return>", self._invoke)
        self.bind("<space>", self._invoke)
        self.bind("<Enter>", lambda e: self.config(bg=self.hover_bg))
        self.bind("<Leave>", lambda e: self.config(bg=self.normal_bg))

    def _invoke(self, event=None):
        self.command()
        return "break"   # anders start Enter of spatie ook nog een nieuw spel

    def set_colours(self, bg, fg):
        self.normal_bg = self.hover_bg = bg
        self.config(bg=bg, fg=fg)


class ConfirmButton(FlatButton):
    """Een knop die een tweede klik vraagt als er iets verloren kan gaan."""

    CONFIRM_MS = 3000   # daarna vervalt de vraag

    def __init__(self, master, command, needs_confirm, question=lambda: tr("confirm"), **options):
        super().__init__(master, command, **options)
        self.needs_confirm = needs_confirm
        self.question = question   # geeft de tekst voor de tweede klik
        self.label = ""
        self.job = None     # loopt zolang de knop op de tweede klik wacht

    def set_text(self, text):
        self.label = text
        self.disarm()

    def disarm(self):
        """Zet de knop terug naar de gewone tekst."""
        if self.job is not None:
            self.after_cancel(self.job)
            self.job = None
        self.config(text=self.label)

    def _invoke(self, event=None):
        if self.job is None and self.needs_confirm():
            self.config(text=self.question())
            self.job = self.after(self.CONFIRM_MS, self.disarm)
        else:
            self.disarm()
            self.command()
        return "break"


class RewardLabel(tk.Label):
    """Hoe ver de speler is met de beloning: een ster per gewonnen spelvorm."""

    def show(self, profile):
        if not REWARD:
            self.config(text="")
            return
        left = [key for key in MODES if key not in profile.beaten]
        done = len(MODES) - len(left)
        stars = "★" * done + "☆" * len(left)
        if left:
            text = tr("reward_goal", stars=stars, modes=", ".join(map(mode_name, left)))
        else:
            text = tr("reward_reached", stars=stars, name=CREATOR_NAME)
        self.config(text=text, fg=GOLD if done else MUTED)


class LanguageSwitch(tk.Frame):
    """Taalkeuze: NL of EN."""

    def __init__(self, master, on_language):
        super().__init__(master, bg=BG)
        self.buttons = {}
        for code in ("nl", "en"):
            button = FlatButton(
                self, lambda c=code: on_language(c), text=code.upper(), size=11, padx=12, pady=5
            )
            button.pack(side="left")
            self.buttons[code] = button

    def relabel(self):
        # Markeer de gekozen taal
        for code, button in self.buttons.items():
            active = code == get_language()
            button.set_colours(ACCENT if active else PANEL2, "#ffffff" if active else MUTED)
