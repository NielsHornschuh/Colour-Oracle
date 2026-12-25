"""Controleert config.py bij het opstarten, zodat een tikfout een duidelijke melding geeft."""

from colour_oracle import config
from colour_oracle.engine.strategies import STRATEGY_CLASSES
from colour_oracle.i18n import TEXT


def _is_number(value):
    # bool is in Python ook een int, maar hier nooit bedoeld als getal
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _check_modes(modes, default):
    if not isinstance(modes, dict) or not modes:
        return ["MODES moet minstens één spelvorm bevatten."]
    problems = []
    for key, value in modes.items():
        if not isinstance(value, (tuple, list)) or len(value) != 2:
            problems.append(f"MODES[{key!r}] moet (aantal rondes, drempel) zijn.")
            continue
        rounds, threshold = value
        if not _is_int(rounds) or rounds < 1:
            problems.append(f"MODES[{key!r}]: het aantal rondes moet een geheel getal vanaf 1 zijn.")
        if not _is_number(threshold) or not 0 < threshold <= 1:
            problems.append(f"MODES[{key!r}]: de drempel moet tussen 0 en 1 liggen, zoals 0.27.")
    if default not in modes:
        problems.append(f"DEFAULT_MODE {default!r} staat niet in MODES.")
    return problems


def _check_strategies(active, floor):
    # Een losse string zou letter voor letter gelezen worden: ("bias") is geen tuple
    if not isinstance(active, (tuple, list)) or not active:
        return ["ACTIVE_STRATEGIES moet een lijst met minstens één strategie zijn."]
    problems = []
    unknown = [key for key in active if key not in STRATEGY_CLASSES]
    if unknown:
        problems.append(
            f"Onbekende sleutel in ACTIVE_STRATEGIES: {', '.join(map(repr, unknown))}. "
            f"Kies uit: {', '.join(STRATEGY_CLASSES)}."
        )
    if len(set(active)) != len(active):
        problems.append("ACTIVE_STRATEGIES bevat een dubbele sleutel.")
    if not _is_number(floor) or not 0 <= floor < 1 / len(active):
        problems.append(
            f"FLOOR moet minstens 0 en kleiner dan {1 / len(active):.3f} zijn "
            f"(1 gedeeld door {len(active)} strategieën)."
        )
    return problems


def find_problems(cfg=config):
    """Geef een lijst met meldingen over foute instellingen. Leeg betekent: alles klopt."""
    problems = _check_modes(cfg.MODES, cfg.DEFAULT_MODE)
    problems += _check_strategies(cfg.ACTIVE_STRATEGIES, cfg.FLOOR)
    if not _is_number(cfg.ETA) or cfg.ETA <= 0:
        problems.append("ETA moet groter dan 0 zijn.")
    for name in ("REVEAL_MS", "SHUFFLE_MS", "MEMORY_GAMES"):
        value = getattr(cfg, name)
        if not _is_int(value) or value < 0:
            problems.append(f"{name} moet een geheel getal vanaf 0 zijn.")
    for name in ("REWARD", "AI_TALKS"):
        if not isinstance(getattr(cfg, name), bool):
            problems.append(f"{name} moet True of False zijn.")
    if cfg.SEED is not None and not _is_int(cfg.SEED):
        problems.append("SEED moet een geheel getal of None zijn.")
    if cfg.DEFAULT_LANGUAGE not in TEXT:
        problems.append(f"DEFAULT_LANGUAGE moet een van deze zijn: {', '.join(TEXT)}.")
    return problems
