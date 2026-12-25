"""Lijngrafiek van de AI-nauwkeurigheid per ronde, voor het eindscherm."""

import tkinter as tk

from colour_oracle.i18n import tr
from colour_oracle.ui.scaling import px
from colour_oracle.ui.theme import ACCENT, FG, FONT, MUTED, PANEL, PANEL2


class AccuracyChart(tk.Canvas):
    """De nauwkeurigheid na elke ronde, met de drempel als stippellijn.

    De eerste rondes ontbreken bewust: na één ronde is de nauwkeurigheid altijd
    0% of 100%, en die uitschieters zouden de rest van de lijn platdrukken.
    Beweeg met de muis over de grafiek om een ronde af te lezen.
    """

    FIRST_ROUND = 5

    def __init__(self, master):
        self.w, self.h = px(540), px(132)
        super().__init__(master, width=self.w, height=self.h, bg=PANEL, highlightthickness=0)
        self.x0, self.x1 = px(44), self.w - px(56)
        self.y0, self.y1 = px(20), self.h - px(20)
        self.points = []     # (ronde, nauwkeurigheid, x, y)
        self.bind("<Motion>", self._hover)
        self.bind("<Leave>", lambda e: self.delete("hover"))

    def _text(self, x, y, text, **options):
        options = {"fill": MUTED, "font": (FONT, 9), **options}
        return self.create_text(x, y, text=text, **options)

    def show(self, history, threshold):
        """history[i] is de nauwkeurigheid na ronde i + 1, als aandeel van 0 tot 1."""
        self.delete("all")
        first = min(self.FIRST_ROUND, len(history))
        last = len(history)
        shown = history[first - 1:]
        top = max(0.5, threshold, *shown)

        def y_of(share):
            return self.y1 - (self.y1 - self.y0) * share / top

        span = max(1, last - first)
        self.points = [
            (first + i, share, self.x0 + (self.x1 - self.x0) * i / span, y_of(share))
            for i, share in enumerate(shown)
        ]

        # Assen: alleen de nullijn, de drempel en de eerste en laatste ronde
        self.create_line(self.x0, self.y1, self.x1, self.y1, fill=PANEL2)
        self._text(self.x0 - px(8), self.y1, "0%", anchor="e")
        self.create_line(
            self.x0, y_of(threshold), self.x1, y_of(threshold), fill=MUTED, dash=(4, 4)
        )
        self._text(self.x0 - px(8), y_of(threshold), f"{threshold * 100:g}%", anchor="e")
        self._text(self.x0, self.y1 + px(11), tr("chart_round", n=first), anchor="w")
        self._text(self.x1, self.y1 + px(11), tr("chart_round", n=last), anchor="e")
        self._text(self.x0, px(8), tr("chart_title"), anchor="w")

        # De lijn, met een punt en een percentage aan het eind
        if len(self.points) > 1:
            self.create_line(
                *[value for _, _, x, y in self.points for value in (x, y)],
                fill=ACCENT, width=px(2), joinstyle="round", capstyle="round",
            )
        _, share, x, y = self.points[-1]
        self._dot(x, y)
        self._text(
            x + px(10), y, f"{share * 100:.1f}%", anchor="w", fill=FG, font=(FONT, 10, "bold")
        )

    def _dot(self, x, y, tag=""):
        r = px(4)
        self.create_oval(
            x - r, y - r, x + r, y + r, fill=ACCENT, outline=PANEL, width=px(2), tags=(tag,)
        )

    def _hover(self, event):
        self.delete("hover")
        if not self.points:
            return
        number, share, x, y = min(self.points, key=lambda point: abs(point[2] - event.x))
        self.create_line(x, self.y0, x, self.y1, fill=MUTED, tags=("hover",))
        self._dot(x, y, "hover")
        # De uitlezing staat vast rechtsboven, zodat die de lijn nooit bedekt
        self._text(
            self.x1, px(8), tr("chart_hover", n=number, pct=f"{share * 100:.1f}"),
            anchor="e", fill=FG, tags=("hover",),
        )
