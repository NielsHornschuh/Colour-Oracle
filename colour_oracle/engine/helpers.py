"""Kleine hulpfuncties voor kansen en tegelvolgordes."""

import random

from colour_oracle.constants import N, UNIFORM


def normalize(values):
    """Schaal waarden zodat ze optellen tot 1. Bij een som van 0 volgt UNIFORM."""
    total = sum(values)
    if total <= 0:
        return list(UNIFORM)
    return [v / total for v in values]


def argmax_random(dist, rng):
    """Kies de index met de hoogste kans. Bij een gelijke stand beslist het lot."""
    best = max(dist)
    ties = [i for i, p in enumerate(dist) if abs(p - best) < 1e-9]
    return rng.choice(ties)


def to_colour_dist(pos_dist, order):
    """Zet een verdeling over schermposities om in een verdeling over kleuren.

    Order[positie] is de kleur die op die positie staat in de huidige ronde.
    """
    dist = [0.0] * N
    for pos, p in enumerate(pos_dist):
        dist[order[pos]] = p
    return dist


def random_order(previous=None, rng=random):
    """Geef een willekeurige tegelvolgorde die verschilt van de vorige.

    Geef een random.Random met een vaste seed mee voor herhaalbare spellen.
    """
    order = list(range(N))
    while True:
        rng.shuffle(order)
        if order != previous:
            return order
