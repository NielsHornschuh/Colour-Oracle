"""Bepaalt wanneer de AI iets zegt, en wat: een verstopte kleurhint of een plagerij."""

from typing import NamedTuple, Optional

from colour_oracle.constants import N, NAMES


class Remark(NamedTuple):
    """Eén opmerking. De tekst staat in i18n.py bij SAY[taal][group][index]."""

    group: str
    index: int
    hint: Optional[int] = None   # de kleur waar de opmerking op zinspeelt


class Talker:
    """Kiest de opmerkingen in één spel.

    De AI legt haar gok altijd vast voordat ze praat, en de hintkleur is puur
    toeval. De hint verraadt dus niets over de gok. Zo is eerlijk te tellen hoe
    vaak een speler de hint volgt: zonder invloed is dat ongeveer 1 op de 4.
    """

    GAPS = (2, 3, 4)     # een opmerking komt steeds zoveel rondes na de vorige
    HINT_SHARE = 0.6     # deel van de opmerkingen dat een kleurhint is

    def __init__(self, lines, rng):
        self.lines = lines        # groep -> teksten, alleen het aantal telt hier
        self.rng = rng
        self.wait = rng.choice(self.GAPS)
        self.unused = {}          # groep -> nog niet gebruikte teksten

    def next_remark(self, log):
        """Geef een opmerking voor de komende ronde, of None als de AI zwijgt.

        `log` bevat de gespeelde rondes, zie Round in insights.py.
        """
        self.wait -= 1
        if self.wait > 0:
            return None
        self.wait = self.rng.choice(self.GAPS)
        if self.rng.random() < self.HINT_SHARE:
            colour = self.rng.randrange(N)
            group = "hint_" + NAMES[colour]
            return Remark(group, self._pick(group), colour)
        group = self._mood(log)
        return Remark(group, self._pick(group))

    def _mood(self, log):
        # Een plagerij past meestal bij wat er net gebeurde. Ze noemt nooit een
        # echte gewoonte van de speler: die zou zichzelf dan gaan corrigeren.
        if not log or self.rng.random() < 0.3:
            return "idle"
        if not log[-1].hit:
            return "miss"
        return "hit_row" if len(log) > 1 and log[-2].hit else "hit"

    def _pick(self, group):
        # Eerst alle teksten van een groep één keer, dan pas herhalen
        if not self.unused.get(group):
            self.unused[group] = list(range(len(self.lines[group])))
        left = self.unused[group]
        return left.pop(self.rng.randrange(len(left)))
