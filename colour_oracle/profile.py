"""Bewaart scores en het geheugen van de AI tussen spellen, in één JSON-bestand."""

import json
import os
import sys
from pathlib import Path

from colour_oracle.config import MEMORY_GAMES
from colour_oracle.constants import N


def profile_path():
    """Waar de voortgang staat: naast de .exe, of in de gebruikersmap bij python main.py."""
    if getattr(sys, "frozen", False):   # PyInstaller zet dit in een uitvoerbaar bestand
        return Path(sys.executable).parent / "colour_oracle.json"
    return Path.home() / ".colour_oracle.json"


EMPTY_SCORE = {"games": 0, "wins": 0, "best": None}


def _is_count(value):
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def _is_share(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and 0 <= value <= 1


def _valid_score(score):
    return (
        isinstance(score, dict)
        and all(_is_count(score.get(key)) for key in EMPTY_SCORE if key != "best")
        and (score.get("best") is None or _is_share(score["best"]))
    )


def _valid_round(item):
    return (
        isinstance(item, list) and len(item) == 3
        and isinstance(item[0], list) and all(_is_count(c) for c in item[0])
        and sorted(item[0]) == list(range(N))
        and all(_is_count(value) and value < N for value in item[1:])
    )


def _valid_game(game):
    return (
        isinstance(game, dict) and _is_share(game.get("threshold"))
        and isinstance(game.get("rounds"), list) and all(map(_valid_round, game["rounds"]))
    )


class Profile:
    """De scores van deze computer en de gegevens van de huidige speler.

    Records en aantallen blijven staan. De gewonnen spelvormen en de spellen die
    de AI onthoudt horen bij één speler: new_player() wist die.

    Het spel moet altijd blijven werken: ontbreekt het bestand of is het
    beschadigd, dan begint het profiel leeg. Lukt opslaan niet, dan gelden de
    scores alleen voor deze sessie.
    """

    def __init__(self, path=None):
        self.path = Path(path) if path is not None else profile_path()
        self.scores = {}    # spelvorm -> score, zie EMPTY_SCORE
        # Van de huidige speler:
        self.beaten = []    # sleutels van de gewonnen spelvormen, elk één keer
        self.memory = []    # spellen in de vorm die Ensemble.reset() verwacht
        self._load()

    def _load(self):
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return
        except (OSError, ValueError):
            data = None
        if not isinstance(data, dict):
            self._keep_broken_file()
            return
        scores, memory = data.get("scores"), data.get("memory")
        if isinstance(scores, dict):
            valid = {key: s for key, s in scores.items() if _valid_score(s)}
            self.scores = {
                key: {field: s.get(field) for field in EMPTY_SCORE} for key, s in valid.items()
            }
        if isinstance(data.get("beaten"), list):
            self.beaten = [key for key in data["beaten"] if isinstance(key, str)]
        if isinstance(memory, list):
            self.memory = [game for game in memory if _valid_game(game)]

    def _keep_broken_file(self):
        # Zet een onleesbaar bestand opzij in plaats van het straks te overschrijven
        try:
            os.replace(self.path, self.path.with_suffix(".broken.json"))
        except OSError:
            pass

    def _save(self):
        # Schrijf eerst een tijdelijk bestand, zodat een crash het profiel niet halveert
        temporary = self.path.with_suffix(".tmp")
        try:
            data = {"scores": self.scores, "beaten": self.beaten, "memory": self.memory}
            temporary.write_text(json.dumps(data), encoding="utf-8")
            os.replace(temporary, self.path)
        except OSError:
            pass

    def score(self, key):
        """De score bij een sleutel, zie score_key(). Nog niet gespeeld geeft overal nul."""
        return dict(self.scores.get(key, EMPTY_SCORE))

    def record(self, key, won, accuracy=None):
        """Verwerk een uitslag en geef True bij een nieuw record.

        `accuracy` is de nauwkeurigheid van de AI, lager is beter. Laat die weg
        bij een spel dat niet is uitgespeeld: dat telt niet mee voor het record.
        """
        score = self.score(key)
        previous = score["best"]
        score["games"] += 1
        score["wins"] += int(won)
        if accuracy is not None and (previous is None or accuracy < previous):
            score["best"] = accuracy
        self.scores[key] = score
        self._save()
        # Het allereerste spel is nog geen verbeterd record
        return previous is not None and score["best"] < previous

    def beat(self, mode_key):
        """De speler won deze spelvorm. Nog een keer winnen telt niet dubbel."""
        if mode_key not in self.beaten:
            self.beaten.append(mode_key)
            self._save()

    def remember(self, threshold, rounds):
        """Bewaar de keuzes van dit spel voor de AI. Alleen de laatste spellen blijven staan."""
        game = {"threshold": threshold, "rounds": [[list(r.order), r.pos, r.guess] for r in rounds]}
        self.memory = (self.memory + [game])[-MEMORY_GAMES:] if MEMORY_GAMES else []
        self._save()

    def new_player(self):
        """Begin schoon voor de volgende speler. De records blijven staan."""
        self.beaten = []
        self.memory = []
        self._save()
