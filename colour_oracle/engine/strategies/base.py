"""De basisklasse: wat het ensemble van elke strategie verwacht."""

from abc import ABC, abstractmethod


class Strategy(ABC):
    """Eén voorspeller in het ensemble.

    Per ronde roept het ensemble eerst predict() aan, voordat de speler kiest,
    en daarna update() met de echte keuze. start_game() volgt aan het begin van
    elk spel: ook als de AI eerdere spellen onthoudt, sluit de eerste keuze van
    een nieuw spel niet aan op de laatste keuze van het vorige.
    """

    label = ""         # naam in het dev screen en op het eindscherm
    learns = True      # False: deze strategie leert niets van de speler

    def __init__(self, rng=None):
        self.rng = rng

    def start_game(self, threshold):
        """Vergeet de laatste keuzes, maar houd wat geleerd is. `threshold` is de drempel."""

    @abstractmethod
    def predict(self, order):
        """Geef een kans per kleur, samen 1. order[positie] is de kleur op die positie."""

    @abstractmethod
    def update(self, colour, pos, ai_guess, order):
        """Leer van de gekozen kleur, de schermpositie, de gok van de AI en de tegelvolgorde."""
