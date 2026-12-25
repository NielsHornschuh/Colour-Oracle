"""Tests voor de regels, instellingen, teksten, inzichten en het profiel."""

import json
import random
import string
import tempfile
import types
import unittest
from pathlib import Path

from colour_oracle import config
from colour_oracle.engine.insights import Round, accuracy_history, analyse
from colour_oracle.i18n import TEXT
from colour_oracle.modes import Mode, get_mode
from colour_oracle.profile import Profile
from colour_oracle.validation import find_problems


class ModeTest(unittest.TestCase):
    def test_max_hits_is_strictly_under_the_threshold(self):
        self.assertEqual(Mode("x", 100, 0.27).max_hits, 26)
        self.assertEqual(Mode("x", 30, 0.30).max_hits, 8)
        for key in config.MODES:
            mode = get_mode(key)
            self.assertLess(mode.max_hits / mode.rounds, mode.threshold)
            self.assertGreaterEqual((mode.max_hits + 1) / mode.rounds, mode.threshold)


class ValidationTest(unittest.TestCase):
    def problems(self, **changes):
        names = [name for name in dir(config) if name.isupper()]
        values = {name: getattr(config, name) for name in names}
        return find_problems(types.SimpleNamespace(**{**values, **changes}))

    def test_shipped_config_is_valid(self):
        self.assertEqual(find_problems(), [])

    def test_mistakes_are_reported(self):
        mistakes = (
            {"ACTIVE_STRATEGIES": ()},
            {"ACTIVE_STRATEGIES": "bias"},
            {"ACTIVE_STRATEGIES": ("bias", "typo")},
            {"ACTIVE_STRATEGIES": ("bias", "bias")},
            {"FLOOR": 0.125},
            {"FLOOR": -0.1},
            {"ETA": 0},
            {"MODES": {}},
            {"MODES": {"normal": 100}},
            {"MODES": {"normal": (0, 0.27)}},
            {"MODES": {"normal": (100, 27)}},
            {"DEFAULT_MODE": "typo"},
            {"REVEAL_MS": -1},
            {"SEED": "abc"},
            {"DEFAULT_LANGUAGE": "de"},
        )
        for change in mistakes:
            with self.subTest(change):
                self.assertTrue(self.problems(**change))


class TextTest(unittest.TestCase):
    def test_languages_have_the_same_keys_and_fields(self):
        def fields(text):
            return {field for _, field, _, _ in string.Formatter().parse(text) if field}

        self.assertEqual(TEXT["nl"].keys(), TEXT["en"].keys())
        for key in TEXT["nl"]:
            self.assertEqual(fields(TEXT["nl"][key]), fields(TEXT["en"][key]), key)


class InsightTest(unittest.TestCase):
    @staticmethod
    def rounds(colours, guess=0):
        rng = random.Random(4)
        made = []
        for colour in colours:
            order = rng.sample(range(4), 4)
            made.append(Round(tuple(order), order.index(colour), guess))
        return made

    def test_never_repeating_a_colour_is_noticed(self):
        found = analyse(self.rounds([i % 4 for i in range(100)]))
        habit = next(i for i in found if i.key == "repeat_colour")
        self.assertEqual(habit.share, 0.0)
        self.assertTrue(habit.clear)

    def test_favourite_colour_is_noticed(self):
        found = analyse(self.rounds([2, 2, 1, 2, 3, 2] * 15))
        habit = next(i for i in found if i.key == "favourite_colour")
        self.assertEqual(habit.value, 2)
        self.assertTrue(habit.clear)

    def test_random_player_is_rarely_accused(self):
        rng = random.Random(5)
        accused = sum(
            any(i.clear for i in analyse(self.rounds([rng.randrange(4) for _ in range(100)])))
            for _ in range(300)
        )
        self.assertLess(accused / 300, 0.12)

    def test_short_game_has_no_insights(self):
        self.assertEqual(analyse(self.rounds([1, 2, 3])), [])

    def test_accuracy_history(self):
        self.assertEqual(accuracy_history(self.rounds([0, 1, 0, 1])), [1.0, 0.5, 2 / 3, 0.5])


class ProfileTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "profile.json"

    def test_scores_survive_a_restart(self):
        profile = Profile(self.path)
        self.assertFalse(profile.record("normal", True, 0.24))   # eerste spel
        self.assertTrue(profile.record("normal", True, 0.22))
        self.assertFalse(profile.record("normal", False))        # niet uitgespeeld
        self.assertEqual(
            Profile(self.path).score("normal"),
            {"games": 3, "wins": 2, "streak": 0, "best_streak": 2, "best": 0.22},
        )

    def test_memory_keeps_the_latest_games_and_can_be_wiped(self):
        profile = Profile(self.path)
        profile.record("quick", True, 0.2)
        for i in range(config.MEMORY_GAMES + 3):
            profile.remember(0.27, [Round((0, 1, 2, 3), i % 4, 0)])
        loaded = Profile(self.path)
        self.assertEqual(len(loaded.memory), config.MEMORY_GAMES)
        self.assertEqual(loaded.memory, profile.memory)
        loaded.forget()
        self.assertEqual(Profile(self.path).memory, [])
        self.assertEqual(Profile(self.path).score("quick")["games"], 1)

    def test_broken_file_is_set_aside(self):
        self.path.write_text("{kapot", encoding="utf-8")
        profile = Profile(self.path)
        self.assertEqual(profile.score("normal")["games"], 0)
        self.assertTrue(self.path.with_suffix(".broken.json").exists())
        profile.record("normal", True, 0.2)
        self.assertEqual(Profile(self.path).score("normal")["games"], 1)

    def test_invalid_parts_are_ignored(self):
        self.path.write_text(json.dumps({
            "scores": {"normal": {"games": "veel"}, "quick": 3},
            "memory": [
                5, {"threshold": 0.27, "rounds": [[[0, 0, 1, 2], 1, 1]]},
                {"threshold": 0.27, "rounds": [[[0, 1, 2, 3], 9, 1]]},
            ],
        }), encoding="utf-8")
        profile = Profile(self.path)
        self.assertEqual((profile.scores, profile.memory), ({}, []))


if __name__ == "__main__":
    unittest.main()
