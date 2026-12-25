"""Het hoofdvenster: bouwt het scherm op en regelt het verloop van het spel."""

import random
import tkinter as tk

from colour_oracle.config import REVEAL_MS, SEED
from colour_oracle.constants import COLOURS, N, NAMES
from colour_oracle.engine.ensemble import Ensemble
from colour_oracle.engine.helpers import random_order
from colour_oracle.engine.insights import Round
from colour_oracle.engine.talker import Talker
from colour_oracle.i18n import SAY, colour_name, get_language, say, set_language, tr
from colour_oracle.modes import get_mode, score_key
from colour_oracle.profile import Profile
from colour_oracle.ui.dev_panel import DevPanel
from colour_oracle.ui.game_over import GameOverScreen
from colour_oracle.ui.home_screen import HomeScreen
from colour_oracle.ui.scaling import enable_dpi_awareness, px, setup
from colour_oracle.ui.speech_bubble import SpeechBubble
from colour_oracle.ui.theme import ACCENT, BAD, BG, FG, FONT, GOLD, GOOD, MUTED, PANEL, PANEL2
from colour_oracle.ui.tile_board import TileBoard
from colour_oracle.ui.widgets import ConfirmButton, FlatButton, LanguageSwitch


class App(tk.Tk):
    """Het hoofdvenster: bouwt het scherm op en regelt het verloop van het spel."""

    WIDTH, HEIGHT = 1120, 740           # beginmaat van het venster
    MIN_WIDTH, MIN_HEIGHT = 1040, 700
    MIN_STAGE = 800                     # smalste spelvlak naast een open dev screen

    def __init__(self, profile=None):
        enable_dpi_awareness()
        super().__init__()
        setup(self, self.HEIGHT)
        self.title("Colour Oracle")
        self.configure(bg=BG)
        self.geometry(f"{px(self.WIDTH)}x{px(self.HEIGHT)}")
        self.minsize(px(self.MIN_WIDTH), px(self.MIN_HEIGHT))

        self.profile = profile if profile is not None else Profile()
        self.brain = Ensemble(seed=SEED)
        self.rng = random.Random(SEED)   # voor de tegelvolgorde
        self.mode = get_mode()
        self.order = list(range(N))
        # Fases: home, waiting (wacht op keuze), reveal, shuffling, over
        self.phase = "home"
        self.log = []               # gespeelde rondes van dit spel, zie Round
        self.demo = False           # was de voorspelling zichtbaar voor een keuze
        self.recorded = False       # is de uitslag van dit spel al verwerkt
        self.remembers = True       # leert de AI in dit spel van eerdere spellen
        self.talker = None          # bepaalt wat de AI zegt, None = de AI zwijgt
        self.remark = None          # opmerking van de AI in de huidige ronde
        self.jobs = []              # geplande after-taken, zodat ze te annuleren zijn
        self.growth = 0             # hoeveel breder het venster werd door het dev screen

        # Links het spelvlak met steeds één scherm, rechts eventueel het dev screen
        self.stage = tk.Frame(self, bg=BG)
        self.stage.pack(side="left", fill="both", expand=True)
        self.dev_panel = DevPanel(
            self, self.brain, self._on_prediction_toggle, self._on_memory_toggle, self.new_player
        )
        self.game = tk.Frame(self.stage, bg=BG)
        self._build_game()
        self.home = HomeScreen(
            self.stage, self.profile, self.start_game, self.set_language,
            memory_is_on=lambda: self.dev_panel.use_memory,
        )
        self.game_over = GameOverScreen(
            self.stage, on_play_again=self.new_game, on_menu=self.show_home
        )

        # Toetsen 1 tot 4 kiezen een schermpositie
        for i in range(N):
            self.bind(str(i + 1), lambda e, i=i: self.pick_position(i))
        self.bind("<Control-Shift-D>", self._toggle_dev)
        self.bind("<Control-Shift-d>", self._toggle_dev)
        self.bind("<Return>", self._restart_key)
        self.bind("<space>", self._restart_key)
        self._apply_language()
        self.show_home()

    # ----- stand van het spel ---------------------------------------------
    @property
    def rounds(self):
        return len(self.log)

    @property
    def hits(self):
        return sum(r.hit for r in self.log)

    @property
    def lost(self):
        """Zodra de treffers boven het maximum uitkomen, staat de nederlaag vast."""
        return self.hits > self.mode.max_hits

    # ----- indeling -------------------------------------------------------
    def _stat(self, parent, column):
        # Eén statistiekvak met titel, waarde en onderschrift. De grid met
        # uniform kolommen houdt alle vakken even breed en even hoog.
        box = tk.Frame(parent, bg=PANEL)
        box.grid(row=0, column=column, sticky="nsew", padx=px(6))
        title = tk.Label(box, text="", bg=PANEL, fg=MUTED, font=(FONT, 9, "bold"))
        title.pack(pady=(px(8), 0))
        value = tk.Label(box, text="", bg=PANEL, fg=FG, font=(FONT, 22, "bold"))
        value.pack()
        caption = tk.Label(box, text="", bg=PANEL, fg=MUTED, font=(FONT, 9))
        caption.pack(pady=(0, px(8)))
        return title, value, caption

    def _build_game(self):
        body = tk.Frame(self.game, bg=BG)
        body.pack(fill="both", expand=True, padx=px(24), pady=px(8))

        # Knoppen onderaan. Ze staan als eerste in de indeling, zodat een laag venster
        # ze nooit wegdrukt. Opnieuw en Menu vragen om bevestiging zodra er gespeeld is.
        buttons = tk.Frame(body, bg=BG)
        buttons.pack(side="bottom", pady=(px(6), 0))
        self.restart_button = ConfirmButton(
            buttons, self.new_game, lambda: self.rounds > 0, self._leave_question
        )
        self.restart_button.pack(side="left", padx=px(2))
        self.menu_button = ConfirmButton(
            buttons, self.show_home, lambda: self.rounds > 0, self._leave_question
        )
        self.menu_button.pack(side="left", padx=px(2))
        # Verschijnt pas als de nederlaag vaststaat, zie _refresh
        self.result_button = FlatButton(buttons, self._game_over, bg=ACCENT, fg="#ffffff")

        tk.Label(
            body, text="Colour Oracle", bg=BG, fg=FG, font=(FONT, 26, "bold")
        ).pack()
        self.subtitle = tk.Label(body, text="", bg=BG, fg=MUTED, font=(FONT, 11))
        self.subtitle.pack(pady=(0, px(8)))

        # Drie statistiekvakken: voortgang, nauwkeurigheid en treffers
        stats = tk.Frame(body, bg=BG)
        stats.pack(fill="x")
        for column in range(3):
            stats.columnconfigure(column, weight=1, uniform="stat")
        self.round_title, self.round_value, self.round_caption = self._stat(stats, 0)
        self.acc_title, self.acc_value, self.acc_caption = self._stat(stats, 1)
        self.hits_title, self.hits_value, self.hits_caption = self._stat(stats, 2)

        # Voortgangsbalk, tekent zichzelf opnieuw bij elke formaatwijziging
        self.progress = tk.Canvas(body, height=px(10), bg=BG, highlightthickness=0)
        self.progress.pack(fill="x", padx=px(6), pady=(px(10), px(8)))
        self.progress.bind("<Configure>", lambda e: self._draw_progress())

        # Kaart met de voorspelling van de AI
        card = tk.Frame(body, bg=PANEL)
        card.pack(fill="x", padx=px(6), pady=px(4))
        self.prediction_title = tk.Label(
            card, text="", bg=PANEL, fg=MUTED, font=(FONT, 9, "bold")
        )
        self.prediction_title.pack(pady=(px(8), px(4)))
        # Het kleurvlak staat boven de tekst en beide staan in het midden. Zo
        # blijft de plek gelijk, ook als de tekst van lengte wisselt.
        self.chip = tk.Label(
            card, text="?", width=4, height=2, bg=PANEL2, fg=FG, font=(FONT, 14, "bold")
        )
        self.chip.pack(pady=(0, px(8)))
        self.card_text = tk.Label(
            card, text="", bg=PANEL, fg=FG, font=(FONT, 15, "bold"), width=34, anchor="center"
        )
        self.card_text.pack(pady=(0, px(8)))

        # De AI praat vanuit haar eigen kaart, naast het kleurvlak
        self.bubble = SpeechBubble(card)

        self.board = TileBoard(body, self.pick_colour)
        self.board.pack(pady=(px(4), 0))
        self.hint_label = tk.Label(body, text="", bg=BG, fg=MUTED, font=(FONT, 10))
        self.hint_label.pack()

        self.language = LanguageSwitch(self.game, self.set_language)
        self.language.place(relx=1.0, x=-px(24), y=px(16), anchor="ne")

    def _show(self, screen):
        # Toon één scherm. De andere verdwijnen echt, zodat Tab daar niet terechtkomt.
        for other in (self.game, self.home, self.game_over):
            if other is not screen:
                other.place_forget()
        screen.place(x=0, y=0, relwidth=1, relheight=1)
        self.focus_set()   # anders blijft de focus op een verdwenen knop staan

    # ----- taal -----------------------------------------------------------
    def set_language(self, code):
        # Wissel de taal en werk alle zichtbare teksten bij
        set_language(code)
        self._apply_language()

    def _apply_language(self):
        self.subtitle.config(text=tr("subtitle", pct=self.mode.pct, rounds=self.mode.rounds))
        self.round_title.config(text=tr("progress"))
        self.acc_title.config(text=tr("ai_accuracy"))
        self.hits_title.config(text=tr("ai_hits"))
        self.hint_label.config(text=tr("hint"))
        self.restart_button.set_text(tr("restart"))
        self.menu_button.set_text(tr("menu"))
        self.result_button.config(text=tr("see_result"))
        self.language.relabel()
        self.dev_panel.relabel()
        self.game_over.relabel()
        self.board.relabel()
        self.home.relabel()
        # Teksten die van de spelstand afhangen
        self._show_card()
        if self.bubble.job is not None and self.remark:
            self.bubble.say(say(self.remark))
        self._refresh()

    # ----- dev screen -----------------------------------------------------
    def _toggle_dev(self, event=None):
        # Ctrl+Shift+D opent of sluit het dev screen
        self.dev_panel.toggle(self.stage)
        self._fit_window()

    def _fit_window(self):
        # Maak het venster breder voor het dev screen, zodat het spel zijn ruimte houdt
        self.update_idletasks()
        width, x = self.winfo_width(), self.winfo_x()
        screen = self.winfo_screenwidth()
        if self.dev_panel.is_open:
            extra = self.dev_panel.winfo_reqwidth()
            self.minsize(px(self.MIN_STAGE) + extra, px(self.MIN_HEIGHT))
            target = max(width, min(width + extra, screen))
        else:
            self.minsize(px(self.MIN_WIDTH), px(self.MIN_HEIGHT))
            target = max(px(self.MIN_WIDTH), width - self.growth)
        if self.state() != "normal":
            self.growth = 0   # een gemaximaliseerd venster houdt zijn maat
            return
        self.growth = target - width if self.dev_panel.is_open else 0
        if 0 <= x < screen:
            x = max(0, min(x, screen - target))   # schuif op als het rechts niet past
        self.geometry(f"{target}x{self.winfo_height()}+{x}+{self.winfo_y()}")

    def _on_prediction_toggle(self):
        # Tijdens het wachten op een keuze werkt de kaart direct bij
        self._show_card()

    def _on_memory_toggle(self):
        self.home.show_memory()

    # ----- spelverloop ----------------------------------------------------
    def _after(self, ms, fn):
        # Plan een taak en onthoud die, zodat een nieuw spel hem kan annuleren
        self.jobs.append(self.after(ms, fn))

    def _cancel_jobs(self):
        for job in self.jobs:
            self.after_cancel(job)
        self.jobs = []
        self.board.cancel()

    def destroy(self):
        # Stop alle lopende taken, anders melden die een fout nadat het venster weg is
        self._cancel_jobs()
        self.home.stop()
        self.restart_button.disarm()
        self.menu_button.disarm()
        self.dev_panel.new_player_button.disarm()
        self.bubble.hide()
        super().destroy()

    def _restart_key(self, event=None):
        # Enter of spatie start een nieuw spel op het eindscherm en op het beginscherm
        if self.phase == "over":
            self.new_game()
        elif self.phase == "home":
            self.start_game()

    def _leave_game(self):
        # Weglopen redt de winreeks niet: anders kan een speler een spel dat slecht
        # gaat steeds opnieuw beginnen. Staat het verlies al vast, dan telt het gewoon mee.
        self._cancel_jobs()
        self.bubble.hide()
        if self.lost:
            self._record_result()
        elif self._streak_at_risk():
            self.profile.break_streak()

    def _streak_at_risk(self):
        return self.rounds > 0 and self.profile.streak > 0 and not (self.recorded or self.demo)

    def _leave_question(self):
        return tr("confirm_streak" if self._streak_at_risk() else "confirm")

    def _record_result(self):
        # Verwerk de uitslag één keer. Een demo telt niet mee. Geeft True bij een nieuw record.
        if self.recorded or self.demo:
            return False
        self.recorded = True
        finished = self.rounds >= self.mode.rounds
        return self.profile.record(
            score_key(self.mode, self.talker is not None), won=not self.lost,
            accuracy=self.hits / self.rounds if finished else None,
        )

    def show_home(self):
        # Toon het beginscherm. Het spel staat vergrendeld tot de speler start.
        self._leave_game()
        self.phase = "home"
        self.board.set_locked(True)
        self._show(self.home)
        self.home.start()

    def new_player(self):
        # Vanuit het dev screen, op elk moment: de volgende speler begint schoon op het
        # beginscherm. Een lopend spel vervalt.
        self.profile.new_player()
        self.show_home()

    def start_game(self):
        self.home.stop()
        self.mode = self.home.mode
        self.new_game()

    def new_game(self):
        self._leave_game()
        self.log = []
        self.demo = False
        self.recorded = False
        self.remembers = self.dev_panel.use_memory
        self.brain.reset(
            threshold=self.mode.threshold,
            memory=self.profile.memory if self.remembers else (),
        )
        self.rng = random.Random(SEED)
        # Een eigen loting, zodat praten de tegelvolgorde niet verandert
        voice = random.Random(self.rng.random())
        self.talker = Talker(SAY[get_language()], voice) if self.home.talks else None
        self.remark = None
        self.order = random_order(rng=self.rng)
        self.board.clear_highlight()
        self.board.set_order(self.order, animate=False)
        # De AI legt de gok vast voordat de speler iets kiest
        self.brain.begin_round(self.order)
        self.phase = "waiting"
        self._show(self.game)
        self._apply_language()
        self.board.set_locked(False)

    def pick_colour(self, colour):
        # Een klik op een tegel wordt omgezet naar de schermpositie van die kleur
        self.pick_position(self.order.index(colour))

    def pick_position(self, pos):
        if self.phase != "waiting":
            return
        self.phase = "reveal"
        self.board.set_locked(True)
        # De gok stond al vast voor deze keuze, pas bij resolve() leert de AI ervan
        played = Round(
            tuple(self.order), pos, self.brain.final, self.remark.hint if self.remark else None
        )
        self.brain.resolve(pos)
        self.log.append(played)
        self.board.highlight(played.colour, played.guess)
        self._show_card()
        self._refresh()
        self._after(REVEAL_MS, self._next_round)

    def _next_round(self):
        self.board.clear_highlight()
        if self.rounds >= self.mode.rounds:
            self._game_over()
            return
        self.order = random_order(self.order, self.rng)
        self.phase = "shuffling"
        # De nieuwe gok wordt vastgelegd terwijl de tegels nog schuiven
        self.brain.begin_round(self.order)
        self._show_card()
        # Pas nu mag de AI praten: haar gok staat al vast
        self.remark = self.talker.next_remark(self.log) if self.talker else None
        if self.remark:
            self.bubble.say(say(self.remark))
        self.board.set_order(self.order, animate=True, on_done=self._ready)

    def _ready(self):
        # De animatie is klaar: de speler mag weer kiezen
        self.phase = "waiting"
        self.board.set_locked(False)
        self._refresh()

    def _game_over(self):
        # Na de laatste ronde, of eerder als de speler een zekere nederlaag afbreekt
        self._cancel_jobs()
        self.bubble.hide()
        self.phase = "over"
        self.board.set_locked(True)
        new_best = self._record_result()
        if self.remembers and not self.demo:
            self.profile.remember(self.mode.threshold, self.log)
        self.game_over.show(
            self.mode, self.log, self.brain, self.profile, self.demo, new_best
        )
        self._show(self.game_over)

    # ----- weergave -------------------------------------------------------
    def _draw_progress(self):
        self.progress.delete("all")
        width, height = self.progress.winfo_width(), px(10)
        self.progress.create_rectangle(0, 0, width, height, fill=PANEL2, outline="")
        self.progress.create_rectangle(
            0, 0, width * self.rounds / self.mode.rounds, height, fill=ACCENT, outline=""
        )

    def _show_card(self):
        # De kaart toont na een keuze de uitslag. Voor een keuze blijft de gok
        # verzegeld met een vraagteken, tenzij het dev screen die zichtbaar maakt.
        if self.phase == "reveal":
            played = self.log[-1]
            self.chip.config(text="", bg=COLOURS[NAMES[played.guess]])
            self.card_text.config(
                text=tr(
                    "ai_predicted", colour=colour_name(played.guess),
                    result=tr("hit") if played.hit else tr("miss"),
                ),
                fg=BAD if played.hit else GOOD,
            )
        elif self.phase in ("waiting", "shuffling") and self.dev_panel.show_prediction:
            self.demo = True   # vanaf nu is winnen geen kunst meer
            predicted = self.brain.final
            self.chip.config(text="", bg=COLOURS[NAMES[predicted]])
            self.card_text.config(text=tr("locked_in", colour=colour_name(predicted)), fg=FG)
        else:
            self.chip.config(text="?", bg=PANEL2)
            self.card_text.config(text=tr("sealed"), fg=FG)
        self.prediction_title.config(
            text=tr("ai_prediction") + (f"  ·  {tr('demo_tag')}" if self.demo else ""),
            fg=GOLD if self.demo else MUTED,
        )

    def _refresh(self):
        total, hits, lost = self.mode.rounds, self.hits, self.lost
        # Rondeteller: tijdens het wachten en schudden telt de lopende ronde mee
        current = min(self.rounds + (1 if self.phase in ("waiting", "shuffling") else 0), total)
        current = max(current, 1)
        self.round_value.config(text=tr("round_value", n=current, total=total))
        left = total - self.rounds
        self.round_caption.config(
            text=tr("left_one" if left == 1 else "left_other", n=left)
        )
        # Nauwkeurigheid: groen onder de drempel, rood erboven
        if self.rounds:
            accuracy = hits / self.rounds
            under = accuracy < self.mode.threshold
            self.acc_value.config(text=f"{accuracy * 100:.1f}%", fg=GOOD if under else BAD)
        else:
            self.acc_value.config(text="--", fg=FG)
        self.acc_caption.config(text=tr("must_finish", pct=self.mode.pct))
        self.hits_value.config(text=str(hits), fg=BAD if lost else FG)
        self.hits_caption.config(
            text=tr("defeat_locked") if lost else tr("limit", n=self.mode.max_hits),
            fg=BAD if lost else MUTED,
        )
        # Staat de nederlaag vast, dan hoeft de speler de rest niet uit te spelen
        if lost:
            self.result_button.pack(side="left", padx=px(2))
        else:
            self.result_button.pack_forget()
        self._draw_progress()
        self.dev_panel.refresh()
