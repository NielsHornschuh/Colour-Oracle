"""De spelvormen uit config.py, met de waarden die daaruit volgen."""

import math
from typing import NamedTuple

from colour_oracle.config import DEFAULT_MODE, MODES


class Mode(NamedTuple):
    """Eén spelvorm: het aantal rondes en de drempel voor de AI."""

    key: str
    rounds: int
    threshold: float

    @property
    def max_hits(self):
        """Maximaal aantal AI-treffers waarbij de AI nog strikt onder de drempel blijft.

        De 1e-9 voorkomt een afrondingsfout bij floats (bijvoorbeeld 0.27 * 100).
        """
        return math.ceil(self.threshold * self.rounds - 1e-9) - 1

    @property
    def pct(self):
        """De drempel als tekst, zonder overbodige nullen: 0.27 wordt "27"."""
        return f"{self.threshold * 100:g}"


def get_mode(key=DEFAULT_MODE):
    """Geef de spelvorm bij een sleutel uit MODES."""
    rounds, threshold = MODES[key]
    return Mode(key, rounds, threshold)


def score_key(mode, talks):
    """Sleutel voor de scores. Een spel met pratende AI heeft een eigen record."""
    return mode.key + "_talk" if talks else mode.key
