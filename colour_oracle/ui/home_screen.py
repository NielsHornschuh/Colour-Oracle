"""Beginscherm: titel, doel van het spel, spelvorm, taalkeuze, een startknop en een verwijzing voor uitleg."""

# Lazy import (Python 3.15+), zie colour_oracle/__init__.py
__lazy_modules__ = {"math"}

import math
import tkinter as tk

from colour_oracle.config import AI_TALKS, CREATOR_NAME, MODES
from colour_oracle.constants import COLOURS, N, NAMES
from colour_oracle.i18n import mode_name, tr
from colour_oracle.modes import get_mode, score_key
from colour_oracle.ui.drawing import rounded_points
from colour_oracle.ui.scaling import px
from colour_oracle.ui.theme import ACCENT, ACCENT_HOVER, BG, FG, FONT, GOLD, GOOD, MUTED, PANEL, PANEL2
from colour_oracle.ui.widgets import FlatButton, LanguageSwitch, StreakLabel


class HomeScreen(tk.Frame):
    """Beginscherm. De gekozen spelvorm en of de AI praat worden hier bewaard."""

    def __init__(self, master, profile, on_start, on_language, memory_is_on):
        super().__init__(master, bg=BG)
        self.profile = profile
        self.mode = get_mode()
        self.memory_is_on = memory_is_on
        self.talks = AI_TALKS     # praat de AI tijdens het spel
        self.job = None           # lopende animatiestap
        self.tick = 0
        self.offsets = [0.0] * N  # huidige verticale afwijking per kleurvlak

        card = tk.Frame(self, bg=BG)
        card.place(relx=0.5, rely=0.48, anchor="center")

        # Vier kleurvlakken die zachtjes op en neer zweven
        tile, gap = px(60), px(16)
        self.canvas = tk.Canvas(
            card, width=N * tile + (N - 1) * gap, height=tile + px(28), bg=BG, highlightthickness=0
        )
        self.canvas.pack()
        self.tiles = []
        for i, name in enumerate(NAMES):
            x = i * (tile + gap)
            fill = COLOURS[name]
            self.tiles.append(self.canvas.create_polygon(
                rounded_points(x, px(14), x + tile, px(14) + tile, px(16)),
                smooth=True, fill=fill, outline=fill,
            ))

        # De titel: elke letter in een eigen kleur uit het kleurenpalet
        title = tk.Frame(card, bg=BG)
        title.pack()
        palette = list(COLOURS.values())
        shade = 0
        for char in "Colour Oracle":
            if char == " ":
                tk.Label(title, text=" ", bg=BG, font=(FONT, 32, "bold")).pack(side="left")
                continue
            tk.Label(
                title, text=char, bg=BG, fg=palette[shade % N], font=(FONT, 48, "bold")
            ).pack(side="left")
            shade += 1
        self.tagline = tk.Label(card, text="", bg=BG, fg=FG, font=(FONT, 16))
        self.tagline.pack()

        # Kaart met het doel van het spel
        mission = tk.Frame(card, bg=PANEL)
        mission.pack(pady=(px(10), 0), fill="x")
        self.mission_title = tk.Label(
            mission, text="", bg=PANEL, fg=GOLD, font=(FONT, 10, "bold")
        )
        self.mission_title.pack(pady=(px(12), px(4)))
        self.mission_text = tk.Label(
            mission, text="", bg=PANEL, fg=FG, font=(FONT, 12), justify="center", padx=px(40),
        )
        self.mission_text.pack(pady=(0, px(14)))

        # Spelvormen, met de score van de gekozen vorm eronder
        modes = tk.Frame(card, bg=BG)
        modes.pack(pady=(px(10), px(2)))
        self.mode_buttons = {}
        for key in MODES:
            button = FlatButton(modes, lambda k=key: self._choose_mode(k), size=11, pady=7)
            button.pack(side="left", padx=px(2))
            self.mode_buttons[key] = button
        self.talk_button = FlatButton(card, self._toggle_talk)
        self.talk_button.pack(pady=(0, px(4)))
        self.streak_label = StreakLabel(card, bg=BG, font=(FONT, 12, "bold"))
        self.streak_label.pack()
        self.score_label = tk.Label(card, text="", bg=BG, fg=MUTED, font=(FONT, 10))
        self.score_label.pack()

        # Startknop met hover-effect
        self.button = FlatButton(
            card, on_start, bg=ACCENT, fg="#ffffff", hover=ACCENT_HOVER, size=20, padx=80, pady=10
        )
        self.button.pack(pady=(px(8), px(2)))
        self.enter_hint = tk.Label(card, text="", bg=BG, fg=MUTED, font=(FONT, 10))
        self.enter_hint.pack()

        # Wat de AI van deze speler weet
        self.memory_label = tk.Label(card, text="", bg=BG, fg=MUTED, font=(FONT, 10))
        self.memory_label.pack(pady=(px(8), 0))

        # Verwijzing onderaan het scherm
        self.footer = tk.Label(self, text="", bg=BG, fg=MUTED, font=(FONT, 11))
        self.footer.place(relx=0.5, rely=1.0, y=-px(14), anchor="s")

        # Taalkeuze rechtsboven
        self.language = LanguageSwitch(self, on_language)
        self.language.place(relx=1.0, x=-px(24), y=px(16), anchor="ne")

    def relabel(self):
        # Zet alle teksten in de huidige taal, passend bij de gekozen spelvorm
        self.tagline.config(text=tr("tagline"))
        self.mission_title.config(text=tr("mission_title"))
        self.mission_text.config(
            text=tr("mission", pct=self.mode.pct, rounds=self.mode.rounds)
        )
        self.button.config(text=tr("play"))
        self.enter_hint.config(text=tr("press_enter"))
        self.footer.config(text=tr("footer", name=CREATOR_NAME))
        self.language.relabel()
        for key, button in self.mode_buttons.items():
            button.config(
                text=tr("mode_button", name=mode_name(key), rounds=get_mode(key).rounds)
            )
            active = key == self.mode.key
            button.set_colours(ACCENT if active else PANEL2, "#ffffff" if active else MUTED)
        self.talk_button.config(text=tr("talk", state=tr("on" if self.talks else "off")))
        self.talk_button.set_colours(PANEL2, GOOD if self.talks else MUTED)
        self.streak_label.show(self.profile)
        self._show_score()
        self.show_memory()

    def _choose_mode(self, key):
        self.mode = get_mode(key)
        self.relabel()

    def _show_score(self):
        score = self.profile.score(score_key(self.mode, self.talks))
        if not score["games"]:
            self.score_label.config(text=tr("score_empty"))
            return
        best = "--" if score["best"] is None else f"{score['best'] * 100:.1f}%"
        self.score_label.config(text=tr("score", best=best, wins=score["wins"], games=score["games"]))

    def show_memory(self):
        """Werk de regel over het geheugen bij, ook na een wissel in het dev screen."""
        games = len(self.profile.memory)
        if not self.memory_is_on():
            text = tr("memory_off")
        elif games == 0:
            text = tr("memory_none")
        else:
            text = tr("memory_one" if games == 1 else "memory_other", n=games)
        self.memory_label.config(text=text)

    def _toggle_talk(self):
        self.talks = not self.talks
        self.relabel()

    def start(self):
        # Ververs de scores en start de zweefanimatie
        self.relabel()
        self.stop()
        self.tick = 0
        self._animate()

    def stop(self):
        if self.job is not None:
            self.after_cancel(self.job)
            self.job = None

    def _animate(self):
        # Elk kleurvlak zweeft met een eigen fase, zodat ze een golf vormen
        for i, item in enumerate(self.tiles):
            dy = math.sin(self.tick * 0.12 + i * 0.9) * px(8)
            self.canvas.move(item, 0, dy - self.offsets[i])
            self.offsets[i] = dy
        self.tick += 1
        self.job = self.after(33, self._animate)
