"""Alle zichtbare teksten in het Nederlands en het Engels, en de taalkeuze."""

from colour_oracle.config import DEFAULT_LANGUAGE
from colour_oracle.constants import NAMES


# Huidige taal. Lees die altijd met get_language() en niet met een directe import
# van LANG: een import kopieert de waarde en ziet een taalwissel niet.
LANG = DEFAULT_LANGUAGE

# Alle zichtbare teksten staan hier, per taal. Met {naam} worden waarden ingevuld.
TEXT = {
    "en": {
        "subtitle": "Keep the AI under {pct}% accuracy for {rounds} rounds. Tiles shuffle after every round.",
        "progress": "PROGRESS", "ai_accuracy": "AI ACCURACY", "ai_hits": "AI HITS",
        "round_value": "Round {n} / {total}",
        "left_one": "{n} round left", "left_other": "{n} rounds left",
        "must_finish": "must finish under {pct}%",
        "limit": "limit {n}", "defeat_locked": "defeat locked in",
        "ai_prediction": "AI PREDICTION",
        "sealed": "Locked in. Make your move.",
        "locked_in": "AI has locked in {colour}.",
        "ai_predicted": "AI predicted {colour}.  {result}",
        "hit": "HIT", "miss": "MISS",
        "you_ai": "YOU + AI", "you": "YOU", "ai": "AI",
        "hint": "Click a tile or press 1 to 4. Keys follow the screen position.",
        "restart": "Restart",
        "victory": "VICTORY!", "defeat": "DEFEAT!",
        "win_msg": "You successfully outsmarted the AI's pattern recognition.",
        "lose_msg": "The AI figured out your patterns.",
        "final_stats": "Final AI accuracy: {pct:.1f}%   ({hits} {word} in {rounds} rounds)",
        "word_one": "hit", "word_other": "hits",
        "win_note": "To win, the AI had to stay under {pct}% ({max} hits or fewer).",
        "top_strategy": " Its most trusted strategy at the end: {label}.",
        "play_again": "PLAY AGAIN", "back_menu": "Back to menu",
        "tagline": "Can you outsmart the AI?",
        "mission_title": "YOUR MISSION",
        "mission": "The AI tries to guess which tile you will pick, before you pick it.\nKeep its accuracy under {pct}% for {rounds} rounds.\nThe tiles shuffle after every round. Be unpredictable.",
        "play": "PLAY", "press_enter": "or press Enter",
        "footer": "Want to know more? Ask {name} for an explanation.",
        "dev_title": "DEV SCREEN",
        "dev_note": "Showcase only. A visible prediction makes it a demo. Memory changes apply from the next game.",
        "dev_prediction": "Show AI prediction before pick",
        "dev_weights": "Live strategy weights",
        "on": "ON", "off": "OFF",
        "trust_accuracy": "Accuracy readout", "trust_ai": "AI hit or miss", "trust_move": "Tile movement",
        "confirm": "Click again to confirm",
        "menu": "Menu", "see_result": "See result",
        "demo_tag": "DEMO",
        "demo_msg": "Demo mode: the AI's prediction was visible, so this result does not count.",
        "lose_msg_unclear": "No clear pattern, but the AI guessed right just often enough.",
        "new_best": "New record: your lowest AI accuracy in this mode!",
        "chart_title": "AI accuracy per round", "chart_round": "round {n}",
        "chart_hover": "Round {n}: {pct}%",
        "insights_clear": "YOUR PATTERNS (★ = CLEARLY NOT CHANCE)", "insights_unclear": "YOUR CHOICES (NO CLEAR PATTERN)",
        "insight_repeat_colour": "You repeated your last colour {pct}% of the time (chance: 25%)",
        "insight_repeat_position": "You clicked the same position again {pct}% of the time (chance: 25%)",
        "insight_copy_ai": "After a miss you picked the AI's last guess {pct}% of the time (chance: 25%)",
        "insight_favourite_colour": "Your favourite colour was {value}: {pct}% of your picks (chance: 25%)",
        "insight_favourite_position": "Your favourite position was {value}: {pct}% of your picks (chance: 25%)",
        "mode_quick": "Quick", "mode_normal": "Normal", "mode_expert": "Expert",
        "mode_button": "{name} · {rounds} rounds",
        "score": "Record: {best}   ·   Won: {wins} of {games}",
        "score_empty": "This mode has not been played yet.",
        "memory_none": "The AI does not know you yet.",
        "memory_one": "The AI remembers your last game.",
        "memory_other": "The AI remembers your last {n} games.",
        "memory_off": "The AI's memory is off.",
        "new_player": "New player", "new_player_confirm": "Erase streak and AI memory?",
        "talk": "Talking AI: {state}",
        "streak_plain": "Win streak: {n}   ·   Best ever: {best}",
        "streak_goal": "{stars}   Win {left} more in a row for a reward",
        "streak_reward": "{stars}   {n} in a row! Show {name} this screen for your reward",
        "confirm_streak": "Click again: this ends your streak",
        "hint_result": "The AI hinted at a colour {n} times. You followed {k} times (chance: about {expected}).",
        "dev_memory": "AI remembers previous games",
        "colour_Red": "Red", "colour_Blue": "Blue", "colour_Green": "Green", "colour_Yellow": "Yellow",
    },
    "nl": {
        "subtitle": "Houd de AI onder {pct}% nauwkeurigheid gedurende {rounds} rondes. De tegels schudden na elke ronde.",
        "progress": "VOORTGANG", "ai_accuracy": "AI-NAUWKEURIGHEID", "ai_hits": "AI-TREFFERS",
        "round_value": "Ronde {n} / {total}",
        "left_one": "nog {n} ronde", "left_other": "nog {n} rondes",
        "must_finish": "moet onder {pct}% eindigen",
        "limit": "limiet {n}", "defeat_locked": "verlies staat vast",
        "ai_prediction": "AI-VOORSPELLING",
        "sealed": "Vastgelegd. Doe je zet.",
        "locked_in": "De AI heeft {colour} vastgelegd.",
        "ai_predicted": "De AI voorspelde {colour}.  {result}",
        "hit": "RAAK", "miss": "MIS",
        "you_ai": "JIJ + AI", "you": "JIJ", "ai": "AI",
        "hint": "Klik op een tegel of druk op 1 tot 4. De toetsen volgen de positie op het scherm.",
        "restart": "Opnieuw",
        "victory": "GEWONNEN!", "defeat": "VERLOREN!",
        "win_msg": "Je bent de patroonherkenning van de AI te slim af geweest.",
        "lose_msg": "De AI heeft je patronen doorzien.",
        "final_stats": "Eindnauwkeurigheid AI: {pct:.1f}%   ({hits} {word} in {rounds} rondes)",
        "word_one": "treffer", "word_other": "treffers",
        "win_note": "Om te winnen moest de AI onder de {pct}% blijven (maximaal {max} treffers).",
        "top_strategy": " Meest vertrouwde strategie aan het eind: {label}.",
        "play_again": "OPNIEUW SPELEN", "back_menu": "Terug naar het menu",
        "tagline": "Kun jij de AI te slim af zijn?",
        "mission_title": "JOUW MISSIE",
        "mission": "De AI probeert te raden welke tegel jij kiest, nog voordat jij kiest.\nHoud de nauwkeurigheid onder de {pct}% gedurende {rounds} rondes.\nDe tegels schudden na elke ronde. Wees onvoorspelbaar.",
        "play": "SPELEN", "press_enter": "of druk op Enter",
        "footer": "Wil je meer weten? Vraag het aan {name}.",
        "dev_title": "DEV-SCHERM",
        "dev_note": "Alleen voor de showcase. Een zichtbare gok maakt het een demo. Geheugen geldt vanaf het volgende spel.",
        "dev_prediction": "Toon AI-voorspelling voor de keuze",
        "dev_weights": "Live strategiegewichten",
        "on": "AAN", "off": "UIT",
        "trust_accuracy": "Nauwkeurigheid", "trust_ai": "AI raak of mis", "trust_move": "Tegelbeweging",
        "confirm": "Klik nog eens om te bevestigen",
        "menu": "Menu", "see_result": "Bekijk uitslag",
        "demo_tag": "DEMO",
        "demo_msg": "Demomodus: de voorspelling van de AI was zichtbaar, dus deze uitslag telt niet mee.",
        "lose_msg_unclear": "Geen duidelijk patroon, maar de AI gokte net vaak genoeg goed.",
        "new_best": "Nieuw record: je laagste AI-nauwkeurigheid in deze spelvorm!",
        "chart_title": "AI-nauwkeurigheid per ronde", "chart_round": "ronde {n}",
        "chart_hover": "Ronde {n}: {pct}%",
        "insights_clear": "JOUW PATRONEN (★ = DUIDELIJK GEEN TOEVAL)", "insights_unclear": "JOUW KEUZES (GEEN DUIDELIJK PATROON)",
        "insight_repeat_colour": "Je herhaalde je laatste kleur in {pct}% van de gevallen (toeval: 25%)",
        "insight_repeat_position": "Je klikte weer op dezelfde positie in {pct}% van de gevallen (toeval: 25%)",
        "insight_copy_ai": "Na een misser koos je de vorige gok van de AI in {pct}% van de gevallen (toeval: 25%)",
        "insight_favourite_colour": "Je favoriete kleur was {value}: {pct}% van je keuzes (toeval: 25%)",
        "insight_favourite_position": "Je favoriete positie was {value}: {pct}% van je keuzes (toeval: 25%)",
        "mode_quick": "Snel", "mode_normal": "Normaal", "mode_expert": "Expert",
        "mode_button": "{name} · {rounds} rondes",
        "score": "Record: {best}   ·   Gewonnen: {wins} van {games}",
        "score_empty": "Deze spelvorm is nog niet gespeeld.",
        "memory_none": "De AI kent je nog niet.",
        "memory_one": "De AI onthoudt je laatste spel.",
        "memory_other": "De AI onthoudt je laatste {n} spellen.",
        "memory_off": "Het geheugen van de AI staat uit.",
        "new_player": "Nieuwe speler", "new_player_confirm": "Winreeks en AI-geheugen wissen?",
        "talk": "Pratende AI: {state}",
        "streak_plain": "Winreeks: {n}   ·   Beste ooit: {best}",
        "streak_goal": "{stars}   Win nog {left} keer op rij voor een beloning",
        "streak_reward": "{stars}   {n} op rij! Laat dit scherm aan {name} zien voor je beloning",
        "confirm_streak": "Klik nog eens: dit stopt je winreeks",
        "hint_result": "De AI zinspeelde {n} keer op een kleur. Je volgde {k} keer (toeval: ongeveer {expected}).",
        "dev_memory": "AI onthoudt eerdere spellen",
        "colour_Red": "Rood", "colour_Blue": "Blauw", "colour_Green": "Groen", "colour_Yellow": "Geel",
    },
}


# Wat de AI zegt als ze mag praten. Elke groep heeft in beide talen evenveel teksten.
# Houd ze kort (hooguit 60 tekens), en noem bij een hint nooit de kleur zelf.
SAY = {
    "en": {
        "hint_Red": (
            "I could go for some strawberries.", "Hot in here. Like a fire engine.",
            "Ketchup or mayonnaise? Ketchup.", "Roses are so overrated.",
        ),
        "hint_Blue": (
            "Such a clear sky today.", "I dream about the sea sometimes.",
            "Whales are fascinating, aren't they?", "I'd love some jeans. If I had legs.",
        ),
        "hint_Green": (
            "Someone just mowed the grass.", "A walk in the forest would do you good.",
            "Frogs can jump really far.", "Eat your broccoli.",
        ),
        "hint_Yellow": (
            "Lovely and sunny, isn't it?", "Do you feel like a banana?",
            "Rubber ducks are underrated.", "Lemons. Just thinking out loud.",
        ),
        "hit": (
            "Got you.", "Too easy.", "I knew that before you did.",
            "Was that really your best attempt?", "And you thought that was random?",
        ),
        "hit_row": (
            "Again. This is getting awkward.", "Should I just play for you?",
            "I'm not even trying.", "You're making this very easy.",
        ),
        "miss": (
            "Lucky. It won't last.", "I let you have that one.", "Interesting. Noted.",
            "Enjoy it while you can.", "That one was on purpose. Obviously.",
        ),
        "idle": (
            "Take your time. I already know.", "Are you sure?", "You hesitated there.",
            "I'd yawn, if I had a mouth.", "The last player was faster.",
            "Don't overthink it. Or do.", "Is everyone watching you right now?",
        ),
    },
    "nl": {
        "hint_Red": (
            "Ik heb wel zin in aardbeien.", "Warm hier. Net een brandweerwagen.",
            "Ketchup of mayonaise? Ketchup.", "Rozen zijn zwaar overschat.",
        ),
        "hint_Blue": (
            "Wat een heldere lucht vandaag.", "Ik droom weleens van de zee.",
            "Walvissen zijn fascinerend, toch?", "Ik wil een spijkerbroek. Nu nog benen.",
        ),
        "hint_Green": (
            "Iemand heeft net het gras gemaaid.", "Een boswandeling zou je goed doen.",
            "Kikkers kunnen echt ver springen.", "Eet je broccoli op.",
        ),
        "hint_Yellow": (
            "Lekker zonnetje, hè?", "Heb je trek in een banaan?",
            "Badeendjes worden onderschat.", "Citroenen. Ik denk even hardop.",
        ),
        "hit": (
            "Hebbes.", "Te makkelijk.", "Ik wist het eerder dan jij.",
            "Was dat echt je beste poging?", "En jij dacht dat dat willekeurig was?",
        ),
        "hit_row": (
            "Alweer. Dit wordt ongemakkelijk.", "Zal ik anders voor je spelen?",
            "Ik doe niet eens mijn best.", "Je maakt het me wel erg makkelijk.",
        ),
        "miss": (
            "Geluk. Dat raakt op.", "Die liet ik je winnen.", "Interessant. Genoteerd.",
            "Geniet ervan zolang het kan.", "Dat was expres. Uiteraard.",
        ),
        "idle": (
            "Neem je tijd. Ik weet het al.", "Weet je het zeker?", "Je aarzelde even.",
            "Ik zou gapen, als ik een mond had.", "De vorige speler was sneller.",
            "Niet te veel nadenken. Of juist wel.", "Kijkt iedereen nu naar jou?",
        ),
    },
}


def set_language(code):
    """Wissel de taal van alle teksten. Onbekende codes worden genegeerd."""
    global LANG
    if code in TEXT:
        LANG = code


def get_language():
    """Geef de code van de huidige taal terug, "nl" of "en"."""
    return LANG


def tr(key, **values):
    """Geef de tekst bij `key` in de huidige taal, met de waarden ingevuld."""
    return TEXT[LANG][key].format(**values)


def colour_name(colour):
    """Naam van een kleur (index) in de huidige taal."""
    return tr("colour_" + NAMES[colour])


def mode_name(key):
    """Naam van een spelvorm in de huidige taal. Een eigen spelvorm zonder vertaling toont zijn sleutel."""
    return TEXT[LANG].get("mode_" + key, key)


def say(remark):
    """Tekst van een opmerking van de AI in de huidige taal, zie Remark in talker.py."""
    return SAY[LANG][remark.group][remark.index]
