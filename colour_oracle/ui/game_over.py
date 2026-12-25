"""Het eindscherm: de uitslag, het verloop van het spel en de patronen van de speler."""

import tkinter as tk

from colour_oracle.engine.insights import accuracy_history, analyse, hint_effect
from colour_oracle.i18n import colour_name, tr
from colour_oracle.ui.accuracy_chart import AccuracyChart
from colour_oracle.ui.scaling import px
from colour_oracle.ui.theme import ACCENT, ACCENT_HOVER, BAD, BG, FG, FONT, GOLD, GOOD, MUTED, PANEL
from colour_oracle.ui.widgets import FlatButton, StreakLabel


class GameOverScreen(tk.Frame):
    """Scherm voor overwinning of nederlaag."""

    INSIGHTS = 3   # aantal gewoontes dat getoond wordt

    def __init__(self, master, on_play_again, on_menu):
        super().__init__(master, bg=BG)
        card = tk.Frame(self, bg=PANEL)
        card.place(relx=0.5, rely=0.5, anchor="center")
        self.title_label = tk.Label(card, text="", bg=PANEL, font=(FONT, 40, "bold"))
        self.title_label.pack(padx=px(70), pady=(px(16), 0))
        self.message = self._line(card, fg=FG, size=14)
        self.message.pack(padx=px(40))
        self.stats = self._line(card, size=12)
        self.stats.pack(pady=(px(8), 0))
        self.streak = StreakLabel(card, bg=PANEL, font=(FONT, 12, "bold"))
        self.streak.pack(pady=(px(4), 0))
        self.best = self._line(card, fg=GOLD, size=11)

        self.chart = AccuracyChart(card)
        self.chart.pack(padx=px(40), pady=(px(6), px(6)))

        # De opvallendste gewoontes van de speler
        self.insights_title = tk.Label(card, text="", bg=PANEL, fg=MUTED, font=(FONT, 9, "bold"))
        self.insights_title.pack(pady=(px(4), px(2)))
        self.insight_labels = [self._line(card, size=11) for _ in range(self.INSIGHTS)]
        for label in self.insight_labels:
            label.pack(padx=px(40))
        # Alleen na een spel met pratende AI: wat de verstopte hints deden
        self.hints = self._line(card, fg=FG, size=11)

        self.note = self._line(card, size=10)
        self.note.pack(padx=px(40), pady=(px(10), 0))
        self.play_button = FlatButton(
            card, on_play_again, bg=ACCENT, fg="#ffffff", hover=ACCENT_HOVER,
            size=16, padx=48, pady=10,
        )
        self.play_button.pack(pady=(px(14), px(4)))
        # Terug naar het beginscherm
        self.menu_button = FlatButton(card, on_menu, bg=PANEL, size=11, bold=False, padx=10, pady=4)
        self.menu_button.pack(pady=(0, px(10)))

    @staticmethod
    def _line(card, fg=MUTED, size=11):
        return tk.Label(card, text="", bg=PANEL, fg=fg, font=(FONT, size), wraplength=px(600))

    def relabel(self):
        # Zet de knoppen in de huidige taal. De rest wordt gevuld bij show().
        self.play_button.config(text=tr("play_again"))
        self.menu_button.config(text=tr("back_menu"))

    def show(self, mode, rounds, brain, profile, demo=False, new_best=False):
        """Vul het scherm met de uitslag van dit spel."""
        hits = sum(r.hit for r in rounds)
        won = hits <= mode.max_hits
        insights = analyse(rounds)[:self.INSIGHTS]
        clear = any(i.clear for i in insights)

        if demo:
            self.title_label.config(text=tr("demo_tag"), fg=GOLD)
            self.message.config(text=tr("demo_msg"))
        elif won:
            self.title_label.config(text=tr("victory"), fg=GOOD)
            self.message.config(text=tr("win_msg"))
        else:
            self.title_label.config(text=tr("defeat"), fg=BAD)
            self.message.config(text=tr("lose_msg" if clear else "lose_msg_unclear"))

        self.stats.config(text=tr(
            "final_stats", pct=hits / len(rounds) * 100, hits=hits,
            word=tr("word_one" if hits == 1 else "word_other"), rounds=len(rounds),
        ))
        self.streak.show(profile)
        self.best.config(text=tr("new_best"))
        self._toggle_line(self.best, new_best, after=self.streak)
        self.chart.show(accuracy_history(rounds), mode.threshold)

        title = tr("insights_clear" if clear else "insights_unclear") if insights else ""
        self.insights_title.config(text=title)
        for i, label in enumerate(self.insight_labels):
            insight = insights[i] if i < len(insights) else None
            # Een ster en een gouden kleur markeren wat duidelijk van toeval afwijkt
            label.config(
                text=self._describe(insight) if insight else "",
                fg=GOLD if insight and insight.clear else MUTED,
            )

        hinted, followed = hint_effect(rounds)
        self.hints.config(text=tr(
            "hint_result", n=hinted, k=followed, expected=f"{hinted / 4:.0f}"
        ))
        self._toggle_line(self.hints, hinted > 0, after=self.insight_labels[-1])

        note = tr("win_note", pct=mode.pct, max=mode.max_hits)
        top = brain.top_strategy()
        if not won and top:
            # Bij een nederlaag: noem de lerende strategie met het hoogste gewicht
            note += tr("top_strategy", label=top.label)
        self.note.config(text=note)

    @staticmethod
    def _toggle_line(label, visible, after):
        # Een verborgen regel neemt geen ruimte in
        if visible:
            label.pack(after=after, padx=px(40), pady=(px(4), 0))
        else:
            label.pack_forget()

    @staticmethod
    def _describe(insight):
        value = insight.value
        if insight.key == "favourite_colour":
            value = colour_name(value)
        elif insight.key == "favourite_position":
            value += 1   # de speler ziet de posities 1 tot 4
        text = tr("insight_" + insight.key, pct=f"{insight.share * 100:.0f}", value=value)
        return "★ " + text if insight.clear else text
