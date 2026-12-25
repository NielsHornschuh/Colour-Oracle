"""Het tekstballonnetje waarmee de AI tegen de speler praat."""

import tkinter as tk

from colour_oracle.ui.drawing import rounded_points
from colour_oracle.ui.scaling import px
from colour_oracle.ui.theme import ACCENT, FONT, PANEL


class SpeechBubble(tk.Canvas):
    """Een ballon naast het kleurvlak van de AI. Hij bedekt nooit een tegel."""

    SHOW_MS = 3500      # daarna verdwijnt de ballon vanzelf
    TEXT_WIDTH = 230    # bij 100% schermschaling
    OFFSET = 40         # afstand tot het midden van de kaart
    TOP = 29            # net onder de titel van de kaart

    def __init__(self, master):
        super().__init__(master, bg=PANEL, highlightthickness=0)
        self.job = None

    def say(self, text):
        """Toon een tekst en vervang de vorige."""
        self.hide()
        self.delete("all")
        tail, pad_x, pad_y = px(12), px(14), px(8)
        label = self.create_text(
            tail + pad_x, pad_y, text=text, anchor="nw", fill="#ffffff",
            font=(FONT, 11, "bold"), width=px(self.TEXT_WIDTH),
        )
        _, _, right, bottom = self.bbox(label)
        width, height = right + pad_x, bottom + pad_y
        self.config(width=width, height=height)
        # Het puntje wijst naar het kleurvlak van de AI
        middle = height / 2
        self.create_polygon(
            0, middle, tail + 1, middle - px(8), tail + 1, middle + px(8), fill=ACCENT, outline=ACCENT
        )
        self.create_polygon(
            rounded_points(tail, 0, width - 1, height - 1, px(12)),
            smooth=True, fill=ACCENT, outline=ACCENT,
        )
        self.tag_raise(label)
        self.place(relx=0.5, x=px(self.OFFSET), y=px(self.TOP))
        self.job = self.after(self.SHOW_MS, self.hide)

    def hide(self):
        if self.job is not None:
            self.after_cancel(self.job)
            self.job = None
        self.place_forget()
