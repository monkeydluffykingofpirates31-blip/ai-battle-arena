"""AI Battle Arena - all AI in one place, fighting for the best answer."""

from .bots import DemoBot, FighterResult, OpenRouterBot
from .catalog import authors, fetch_models, fighters_from_catalog, filter_models
from .engine import run_battle
from .providers import PRESETS, ProviderBot, load_fighters
from .tournament import estimate_calls, plan_heats

__all__ = [
    "DemoBot", "FighterResult", "OpenRouterBot", "ProviderBot",
    "PRESETS", "load_fighters", "run_battle",
    "fetch_models", "filter_models", "authors", "fighters_from_catalog",
    "plan_heats", "estimate_calls",
]
