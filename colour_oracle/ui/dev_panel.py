"""Het dev screen: strategieën met gewichten en schakelaars voor de showcase."""

import tkinter as tk

from colour_oracle.config import AI_TALKS
from colour_oracle.engine.strategies.reaction import ReactionStrategy
from colour_oracle.i18n import tr
from colour_oracle.ui.brain_panel import BrainPanel
from colour_oracle.ui.scaling import px
from colour_oracle.ui.theme import BG, FG, FONT, GOOD, MUTED, PANEL, PANEL2
from colour_oracle.ui.widgets import ConfirmButton


class DevPanel(tk.Frame):
    """Dev screen in een eigen kolom rechts van het spel, zodat het niets bedekt.

    Het toont altijd de strategieën met hun gewichten en heeft drie schakelaars:
      - de voorspelling tonen voor de keuze; zo'n spel telt als demo;
      - het geheugen van de AI;
      - of de AI tegen de speler praat.
    De laatste twee liggen vast bij de start van een spel, dus een wijziging geldt
    vanaf het volgende spel.
    De knop Nieuwe speler wist de gewonnen spelvormen en het geheugen voor de volgende bezoeker.
    """

    def __init__(self, master, brain, on_prediction_toggle, on_talk_toggle, on_new_player):
        super().__init__(master, bg=PANEL, padx=px(16), pady=px(10))
        self.brain = brain
        self.on_prediction_toggle = on_prediction_toggle
        self.on_talk_toggle = on_talk_toggle
        self.is_open = False          # staat het paneel open
        self.show_prediction = False  # schakelaar: AI-voorspelling tonen voor de keuze
        self.use_memory = True        # schakelaar: leert de AI van eerdere spellen
        self.talks = AI_TALKS         # schakelaar: praat de AI tijdens het spel

        self.title_label = tk.Label(self, text="", bg=PANEL, fg=FG, font=(FONT, 12, "bold"))
        self.title_label.pack(anchor="w")
        # Vaste hoogte van twee regels, zodat het paneel in elke taal even groot blijft
        self.note = tk.Label(
            self, text="", bg=PANEL, fg=MUTED, font=(FONT, 9), wraplength=px(BrainPanel.WIDTH),
            justify="left", anchor="nw", height=2,
        )
        self.note.pack(anchor="w", fill="x", pady=(0, px(10)))
        self.prediction_name, self.prediction_state = self._toggle(self._toggle_prediction)
        self.memory_name, self.memory_state = self._toggle(self._toggle_memory)
        self.talk_name, self.talk_state = self._toggle(self._toggle_talk)
        self.new_player_button = ConfirmButton(
            self, on_new_player, needs_confirm=lambda: True,
            question=lambda: tr("new_player_confirm"), fg=FG,
        )
        self.new_player_button.pack(fill="x", pady=px(3))
        # De strategieën en gewichten staan er altijd, dus het paneel heeft een vaste grootte
        self.weights_label = tk.Label(self, text="", bg=PANEL, fg=MUTED, font=(FONT, 9))
        self.weights_label.pack(anchor="w", pady=(px(6), px(4)))
        sub_rows = 3 if "reaction" in brain.active else 0   # de drie vertrouwensbalken
        self.brain_panel = BrainPanel(self, len(brain.strategies), sub_rows)
        self.brain_panel.pack()

    def _toggle(self, command):
        # Een klikbare rij met een AAN/UIT-label. Geeft het naamlabel en het statuslabel terug.
        row = tk.Frame(
            self, bg=PANEL2, cursor="hand2", takefocus=1,
            highlightthickness=px(2), highlightbackground=PANEL, highlightcolor=FG,
        )
        row.pack(fill="x", pady=px(3))
        name = tk.Label(
            row, text="", bg=PANEL2, fg=FG, font=(FONT, 10), anchor="w",
            padx=px(12), pady=px(8),
        )
        name.pack(side="left", fill="x", expand=True)
        state = tk.Label(
            row, text="", bg=BG, fg=MUTED, font=(FONT, 9, "bold"), width=5, pady=px(3)
        )
        state.pack(side="right", padx=px(10))

        def invoke(event):
            command()
            return "break"   # anders start Enter of spatie ook nog een nieuw spel

        for widget in (row, name, state):
            widget.bind("<Button-1>", invoke)
        row.bind("<Return>", invoke)
        row.bind("<space>", invoke)
        return name, state

    def _paint_toggles(self):
        # Kleur en tekst van een statuslabel volgen de stand van de schakelaar
        for state, on in (
            (self.prediction_state, self.show_prediction),
            (self.memory_state, self.use_memory),
            (self.talk_state, self.talks),
        ):
            state.config(
                text=tr("on") if on else tr("off"), bg=GOOD if on else BG,
                fg="#10131c" if on else MUTED,
            )

    def _toggle_prediction(self):
        self.show_prediction = not self.show_prediction
        self._paint_toggles()
        self.on_prediction_toggle()

    def _toggle_memory(self):
        self.use_memory = not self.use_memory
        self._paint_toggles()

    def _toggle_talk(self):
        self.talks = not self.talks
        self._paint_toggles()
        self.on_talk_toggle()

    def relabel(self):
        # Zet alle teksten in de huidige taal
        self.title_label.config(text=tr("dev_title"))
        self.note.config(text=tr("dev_note"))
        self.prediction_name.config(text=tr("dev_prediction"))
        self.memory_name.config(text=tr("dev_memory"))
        self.talk_name.config(text=tr("dev_talk"))
        self.new_player_button.set_text(tr("new_player"))
        self.weights_label.config(text=tr("dev_weights"))
        self._paint_toggles()

    def toggle(self, stage):
        """Open of sluit het paneel rechts van `stage`, het frame met het spel."""
        self.is_open = not self.is_open
        if self.is_open:
            self.pack(side="right", fill="y", before=stage)
            self._render()
        else:
            self.pack_forget()

    def refresh(self):
        # Werk de balken bij, maar alleen als het paneel open staat
        if self.is_open:
            self._render()

    def _render(self):
        items = [(s.label, w) for s, w in zip(self.brain.strategies, self.brain.weights)]
        # Onder de Dodge & Reaction Tracker staat het vertrouwen per zichtbaar signaal
        subs, after = (), None
        for i, strategy in enumerate(self.brain.strategies):
            if isinstance(strategy, ReactionStrategy):
                trust = strategy.trust
                subs = [
                    (tr("trust_accuracy"), trust["accuracy"]),
                    (tr("trust_ai"), trust["ai_result"]),
                    (tr("trust_move"), trust["movement"]),
                ]
                after = i
        self.brain_panel.render(items, subs, after)
