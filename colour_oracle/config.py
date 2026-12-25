"""Instellingen die je zelf kunt aanpassen. Pas een waarde aan, sla op en start opnieuw.

Bij het opstarten controleert colour_oracle/validation.py of de waarden kloppen.
"""

# ---------------------------------------------------------------------------
# Spelinstellingen
# ---------------------------------------------------------------------------
# Spelvormen: sleutel -> (aantal rondes, drempel). De AI moet strikt onder de
# drempel eindigen. Meer rondes betekent minder geluk en meer kunde.
# De namen op het beginscherm staan in i18n.py als "mode_<sleutel>".
MODES = {
    "quick": (30, 0.30),
    "normal": (100, 0.27),
    "expert": (200, 0.26),
}
DEFAULT_MODE = "normal"  # spelvorm die bij het opstarten gekozen is
REVEAL_MS = 750          # hoe lang de gok van de AI zichtbaar blijft na een keuze
SHUFFLE_MS = 250         # duur van de schudanimatie
CREATOR_NAME = "Niels"   # naam op het beginscherm, voor vragen en uitleg
REWARD_STREAK = 3        # zoveel keer op rij winnen levert een beloning op, 0 = geen beloning
AI_TALKS = False         # praat de AI tijdens het spel? Dit is de beginstand op het beginscherm
SEED = None              # vast getal = elk spel dezelfde tegels en AI-loting, None = willekeurig

# ---------------------------------------------------------------------------
# AI-instellingen
# ---------------------------------------------------------------------------
ETA = 1.0                # leersnelheid van de multiplicative weights update
FLOOR = 0.03             # kleinste aandeel dat een strategie mag houden
MEMORY_GAMES = 10        # aantal spellen dat de AI van een speler onthoudt

# Strategieën in het spel, in weergavevolgorde. Haal een sleutel weg om een
# strategie uit te zetten.
# Sleutels: colours, bias, random, streak, step, lag, reaction, position, pair
# "random" staat standaard uit: die leert niets en voegt alleen ruis toe.
ACTIVE_STRATEGIES = (
    "colours", "bias", "streak", "step", "lag", "reaction", "position", "pair",
)

# ---------------------------------------------------------------------------
# Taal
# ---------------------------------------------------------------------------
DEFAULT_LANGUAGE = "nl"   # taal bij het opstarten: "nl" of "en"
