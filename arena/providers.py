"""BYOK fighters: users select chatbots and bring their own API keys.

Keys are read from environment variables on the user's own device.
They are never written into the repo, fighters.json, or any server.
A ChatGPT Plus / Claude Pro subscription is NOT an API key - API
billing is separate, which is why this design exists.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from .bots import OpenRouterBot

# OpenAI-compatible chat-completions endpoints. Any other provider with
# the same format works too: just set "base_url" in fighters.json.
# Claude is easiest through OpenRouter (one key reaches every model).
PRESETS = {
    # One key, hundreds of models - the "many AI" route. The live
    # catalog is fetched by arena/catalog.py, never hard-coded.
    "openrouter": "https://openrouter.ai/api/v1/chat/completions",
    # Direct BYOK keys, one per provider.
    "openai": "https://api.openai.com/v1/chat/completions",
    "anthropic": "https://api.anthropic.com/v1/chat/completions",
    "gemini": "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
    "xai": "https://api.x.ai/v1/chat/completions",  # Grok
    "deepseek": "https://api.deepseek.com/chat/completions",
    "mistral": "https://api.mistral.ai/v1/chat/completions",
    "moonshot": "https://api.moonshot.ai/v1/chat/completions",  # Kimi
    "kimi": "https://api.moonshot.ai/v1/chat/completions",
    "qwen": "https://dashscope-intl.aliyuncs.com/compatible-mode/v1/chat/completions",
    "glm": "https://api.z.ai/api/paas/v4/chat/completions",
    "zai": "https://api.z.ai/api/paas/v4/chat/completions",
    # Open-model hosts: Llama, Qwen, DeepSeek, Gemma and many more
    # behind one key each.
    "groq": "https://api.groq.com/openai/v1/chat/completions",
    "together": "https://api.together.xyz/v1/chat/completions",
    "fireworks": "https://api.fireworks.ai/inference/v1/chat/completions",
    "cerebras": "https://api.cerebras.ai/v1/chat/completions",
    "deepinfra": "https://api.deepinfra.com/v1/openai/chat/completions",
    # Local models on the user's own device, no key, no cost.
    "ollama": "http://localhost:11434/v1/chat/completions",
    "lmstudio": "http://localhost:1234/v1/chat/completions",
}

LOCAL_PROVIDERS = {"ollama", "lmstudio"}


class ProviderBot(OpenRouterBot):
    """One selected fighter, reached with the user's own key."""

    def __init__(self, name: str, model: str, api_key: str, endpoint: str):
        super().__init__(model=model, api_key=api_key)
        self.name = name
        self.ENDPOINT = endpoint


def load_fighters(config_path: str | Path) -> list[ProviderBot]:
    """Build only the fighters the user ticked (selected: true)."""
    config = json.loads(Path(config_path).read_text())
    fighters: list[ProviderBot] = []
    for entry in config.get("fighters", []):
        if not entry.get("selected", True):
            continue
        provider = entry["provider"].lower()
        endpoint = entry.get("base_url") or PRESETS.get(provider)
        if not endpoint:
            raise ValueError(
                f"{entry.get('name', provider)}: unknown provider "
                f"'{provider}' - set base_url in fighters.json."
            )
        key_env = entry.get("api_key_env", "")
        api_key = os.environ.get(key_env, "") if key_env else ""
        if provider not in LOCAL_PROVIDERS and not api_key:
            raise ValueError(
                f"{entry.get('name', provider)}: set {key_env} on your "
                "device first (your key, your bill - it never leaves "
                "your device except to that provider)."
            )
        fighters.append(
            ProviderBot(
                name=entry.get("name") or entry["model"],
                model=entry["model"],
                api_key=api_key or "local",
                endpoint=endpoint,
            )
        )
    if len(fighters) < 2:
        raise ValueError("Select at least 2 fighters in fighters.json.")
    return fighters
