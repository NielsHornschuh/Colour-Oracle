"""Zoekt na afloop patronen in de keuzes van de speler, voor het eindscherm."""

import math
from typing import NamedTuple, Optional

from colour_oracle.constants import N


class Round(NamedTuple):
    """Eén gespeelde ronde. order[positie] is de kleur die op die positie stond."""

    order: tuple
    pos: int      # gekozen schermpositie
    guess: int    # kleur die de AI vooraf vastlegde
    hint: Optional[int] = None   # kleur waar de AI vlak voor de keuze op zinspeelde

    @property
    def colour(self):
        return self.order[self.pos]

    @property
    def hit(self):
        return self.guess == self.colour


class Insight(NamedTuple):
    """Eén gemeten gewoonte, vergeleken met een speler die puur willekeurig kiest."""

    key: str          # hoort bij de tekst "insight_<key>" in i18n.py
    share: float      # gemeten aandeel, 0 tot 1
    strength: float   # vanaf 1 is het verschil met toeval duidelijk
    value: object = None   # de favoriete kleur of positie, als dat van toepassing is

    @property
    def clear(self):
        return self.strength >= 1.0


CHANCE = 1.0 / N
MIN_TRIALS = 8       # met minder kansen zegt een percentage te weinig
# Er worden vijf gewoontes tegelijk getoetst en bij een favoriet ook nog de
# grootste van vier gekozen. Daarom liggen de grenzen hoger dan de gebruikelijke z = 2.
Z_HABIT = 2.6
Z_FAVOURITE = 3.0


def _insight(key, successes, trials, z_limit, value=None):
    if trials < MIN_TRIALS:
        return None
    z = (successes - CHANCE * trials) / math.sqrt(trials * CHANCE * (1.0 - CHANCE))
    return Insight(key, successes / trials, abs(z) / z_limit, value)


def analyse(rounds):
    """Geef alle gemeten gewoontes, de duidelijkste eerst."""
    pairs = list(zip(rounds, rounds[1:]))
    after_miss = [(a, b) for a, b in pairs if not a.hit]
    colours = [sum(r.colour == c for r in rounds) for c in range(N)]
    positions = [sum(r.pos == p for r in rounds) for p in range(N)]
    top_colour = max(range(N), key=lambda c: colours[c])
    top_pos = max(range(N), key=lambda p: positions[p])
    found = [
        _insight("repeat_colour", sum(a.colour == b.colour for a, b in pairs), len(pairs), Z_HABIT),
        _insight("repeat_position", sum(a.pos == b.pos for a, b in pairs), len(pairs), Z_HABIT),
        _insight("copy_ai", sum(b.colour == a.guess for a, b in after_miss), len(after_miss), Z_HABIT),
        _insight("favourite_colour", colours[top_colour], len(rounds), Z_FAVOURITE, top_colour),
        _insight("favourite_position", positions[top_pos], len(rounds), Z_FAVOURITE, top_pos),
    ]
    return sorted((i for i in found if i), key=lambda i: -i.strength)


def hint_effect(rounds):
    """Geef (aantal kleurhints, hoe vaak de speler de hint volgde)."""
    hinted = [r for r in rounds if r.hint is not None]
    return len(hinted), sum(r.colour == r.hint for r in hinted)


def accuracy_history(rounds):
    """De nauwkeurigheid van de AI na elke ronde, als aandeel van 0 tot 1."""
    history, hits = [], 0
    for n, played in enumerate(rounds, start=1):
        hits += played.hit
        history.append(hits / n)
    return history
