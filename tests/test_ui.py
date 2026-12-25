"""Tests voor het spelverloop in het echte venster. Zonder scherm worden ze overgeslagen."""

import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from unittest import mock

from colour_oracle.i18n import get_language, set_language
from colour_oracle.profile import Profile
from colour_oracle.ui.app import App


class AppTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(set_language, get_language())
        # Een eigen profiel, zodat de tests nooit aan echte scores komen
        self.profile = Profile(Path(folder.name) / "profile.json")
        try:
            self.app = App(self.profile)
        except tk.TclError as error:
            self.skipTest(f"geen scherm beschikbaar: {error}")
        self.addCleanup(self.app.destroy)
        self.app.update()

    def start(self, mode="quick"):
        self.app.home._choose_mode(mode)
        self.app.start_game()
        self.app.update()

    def play_round(self, hit):
        """Speel één ronde waarin de AI goed of fout zit, zonder op de animatie te wachten."""
        app = self.app
        guess = app.order.index(app.brain.final)
        app.pick_position(guess if hit else (guess + 1) % 4)
        app._cancel_jobs()
        app._next_round()
        if app.phase == "shuffling":
            app.board.set_order(app.order)   # rondt de animatie direct af
            app._ready()

    def test_win_is_recorded_once(self):
        self.start()
        for _ in range(30):
            self.play_round(hit=False)
        self.assertEqual(self.app.phase, "over")
        self.app.show_home()
        score = self.profile.score("quick")
        self.assertEqual((score["games"], score["wins"], score["best"]), (1, 1, 0.0))

    def test_lost_game_can_be_ended_early(self):
        self.start()
        for i in range(9):
            self.assertFalse(self.app.result_button.winfo_manager())
            self.play_round(hit=True)
        self.assertTrue(self.app.result_button.winfo_manager())
        self.app._game_over()
        self.assertEqual(self.app.phase, "over")
        score = self.profile.score("quick")
        self.assertEqual((score["games"], score["wins"], score["best"]), (1, 0, None))

    def test_leaving_a_lost_game_breaks_the_streak(self):
        self.profile.record("quick", True, 0.2)
        self.start()
        for _ in range(9):
            self.play_round(hit=True)
        self.app.new_game()
        self.assertEqual(self.profile.score("quick")["streak"], 0)
        self.app.show_home()   # het nieuwe, nog lege spel telt niet mee
        self.assertEqual(self.profile.score("quick")["games"], 2)

    def test_visible_prediction_makes_a_demo(self):
        self.start()
        self.play_round(hit=False)
        self.assertFalse(self.app.demo)
        self.app.dev_panel._toggle_prediction()
        self.app.dev_panel._toggle_prediction()   # weer uitzetten helpt niet
        for _ in range(29):
            self.play_round(hit=False)
        self.assertEqual(self.app.phase, "over")
        self.assertEqual(self.profile.score("quick")["games"], 0)
        self.app.new_game()
        self.assertFalse(self.app.demo)

    def test_memory_is_only_kept_when_switched_on(self):
        for expected, on in ((0, False), (1, True)):
            self.app.home.use_memory = on
            self.start()
            for _ in range(30):
                self.play_round(hit=False)
            self.assertEqual(len(self.profile.memory), expected)
            self.app.show_home()

    def test_restart_asks_for_confirmation_after_the_first_round(self):
        self.start()
        self.play_round(hit=False)
        self.app.restart_button._invoke()
        self.assertEqual(self.app.rounds, 1)
        self.app.restart_button._invoke()
        self.assertEqual(self.app.rounds, 0)

    def test_language_switch_during_every_phase(self):
        self.start()
        self.app.pick_position(0)
        for code in ("en", "nl"):
            self.app.set_language(code)   # tijdens het tonen van de uitslag
        self.app._cancel_jobs()
        self.app._next_round()
        self.app.set_language("en")       # tijdens het schudden
        self.assertEqual(self.app.restart_button.cget("text"), "Restart")

    def test_cursor_resets_when_the_board_locks(self):
        self.start()
        self.app.board._hover(0, True)
        self.app.pick_position(0)
        self.assertEqual(str(self.app.board.cget("cursor")), "")

    def test_dev_panel_does_not_cover_the_board(self):
        self.start()
        app, board = self.app, self.app.board
        app._toggle_dev()
        app.update()
        self.assertLessEqual(
            board.winfo_rootx() + board.winfo_width(), app.dev_panel.winfo_rootx()
        )
        app._toggle_dev()

    def test_keyboard_on_a_button_does_not_also_start_a_game(self):
        button = self.app.home.memory_button
        with mock.patch.object(self.app, "new_game") as new_game:
            button.focus_force()
            self.app.update()
            button.event_generate("<Return>")
            self.app.update()
            new_game.assert_not_called()
        self.assertTrue(self.app.home.use_memory)


if __name__ == "__main__":
    unittest.main()
