"""Tests voor de regels, instellingen, teksten, inzichten en het profiel."""

import json
import random
import string
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

from colour_oracle import config
from colour_oracle.constants import NAMES
from colour_oracle.engine.insights import Round, accuracy_history, analyse, hint_effect
from colour_oracle.engine.talker import Talker
from colour_oracle.i18n import SAY, TEXT
from colour_oracle.modes import Mode, get_mode, score_key
from colour_oracle.profile import Profile, profile_path
from colour_oracle.validation import find_problems


class ModeTest(unittest.TestCase):
    def test_max_hits_is_strictly_under_the_threshold(self):
        self.assertEqual(Mode("x", 100, 0.27).max_hits, 26)
        self.assertEqual(Mode("x", 30, 0.30).max_hits, 8)
        self.assertEqual([get_mode(key).max_hits for key in config.MODES], [8, 14, 27])
        for key in config.MODES:
            mode = get_mode(key)
            self.assertLess(mode.max_hits / mode.rounds, mode.threshold)
            self.assertGreaterEqual((mode.max_hits + 1) / mode.rounds, mode.threshold)


class ScoreKeyTest(unittest.TestCase):
    def test_other_round_counts_and_talking_have_their_own_record(self):
        keys = {
            score_key(Mode("quick", rounds, 0.3), talks)
            for rounds in (25, 30) for talks in (False, True)
        }
        self.assertEqual(len(keys), 4)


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
            {"REWARD": 3},
            {"AI_TALKS": "ja"},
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


class TalkTest(unittest.TestCase):
    def test_both_languages_have_the_same_number_of_lines(self):
        def shape(lines):
            return {group: len(texts) for group, texts in lines.items()}

        self.assertEqual(shape(SAY["nl"]), shape(SAY["en"]))
        for name in NAMES:
            self.assertIn("hint_" + name, SAY["nl"])

    def test_hints_never_name_a_colour(self):
        for code, lines in SAY.items():
            names = [TEXT[code]["colour_" + name].lower() for name in NAMES]
            for group, texts in lines.items():
                for text in texts:
                    self.assertLessEqual(len(text), 60, text)
                    if group.startswith("hint_"):
                        self.assertFalse([n for n in names if n in text.lower()], text)

    def test_pace_and_hint_colours(self):
        talker = Talker(SAY["nl"], random.Random(1))
        log = [Round((0, 1, 2, 3), 0, 0), Round((0, 1, 2, 3), 1, 0)]
        remarks = [talker.next_remark(log) for _ in range(6000)]
        spoken = [i for i, remark in enumerate(remarks) if remark]
        gaps = {b - a for a, b in zip(spoken, spoken[1:])}
        self.assertEqual(gaps, set(Talker.GAPS))
        hints = [r.hint for r in remarks if r and r.hint is not None]
        for colour in range(4):
            self.assertAlmostEqual(hints.count(colour) / len(hints), 0.25, delta=0.05)
        for remark in filter(None, remarks):
            self.assertLess(remark.index, len(SAY["nl"][remark.group]))

    def test_hint_effect_counts_only_hinted_rounds(self):
        order = (0, 1, 2, 3)
        rounds = [Round(order, 0, 1, hint=0), Round(order, 1, 1, hint=0), Round(order, 2, 1)]
        self.assertEqual(hint_effect(rounds), (2, 1))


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

    def test_executable_saves_next_to_itself(self):
        folder = self.path.parent
        with mock.patch("sys.frozen", True, create=True), \
                mock.patch("sys.executable", str(folder / "Colour Oracle.exe")):
            self.assertEqual(profile_path(), folder / "colour_oracle.json")
        self.assertEqual(profile_path().parent, Path.home())

    def test_scores_survive_a_restart(self):
        profile = Profile(self.path)
        self.assertFalse(profile.record("normal", True, 0.24))   # eerste spel
        self.assertTrue(profile.record("normal", True, 0.22))
        self.assertFalse(profile.record("normal", False))        # niet uitgespeeld
        loaded = Profile(self.path)
        self.assertEqual(loaded.score("normal"), {"games": 3, "wins": 2, "best": 0.22})

    def test_beating_a_mode_twice_counts_once(self):
        profile = Profile(self.path)
        for mode in ("quick", "quick", "normal"):
            profile.beat(mode)
        self.assertEqual(Profile(self.path).beaten, ["quick", "normal"])

    def test_profile_of_the_previous_version_still_loads(self):
        old = {"games": 1, "wins": 1, "streak": 1, "best_streak": 1, "best": 0.2}
        self.path.write_text(json.dumps({"scores": {"quick": old}, "memory": []}), encoding="utf-8")
        profile = Profile(self.path)
        self.assertEqual(profile.score("quick"), {"games": 1, "wins": 1, "best": 0.2})

    def test_new_player_wipes_memory_and_progress_but_not_records(self):
        profile = Profile(self.path)
        profile.record("quick", True, 0.2)
        for i in range(config.MEMORY_GAMES + 3):
            profile.remember(0.27, [Round((0, 1, 2, 3), i % 4, 0)])
        loaded = Profile(self.path)
        self.assertEqual(len(loaded.memory), config.MEMORY_GAMES)
        self.assertEqual(loaded.memory, profile.memory)
        loaded.beat("quick")
        loaded.new_player()
        fresh = Profile(self.path)
        self.assertEqual((fresh.memory, fresh.beaten), ([], []))
        self.assertEqual(fresh.score("quick")["best"], 0.2)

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
