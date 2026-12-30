"""The many-AI catalog: hundreds of fighters, fetched live.

Hard-coding model names rots fast - models are added and retired
constantly. So the arena fetches OpenRouter's public model list
(no key needed to list), the user searches and ticks as many as
they want, and one OpenRouter key on their device fights them all.
Direct provider keys and local models live in providers.py.
"""

from __future__ import annotations

import json
import urllib.request

from .providers import PRESETS, ProviderBot

MODELS_URL = "https://openrouter.ai/api/v1/models"


def fetch_models(url: str = MODELS_URL, timeout: int = 20) -> list[dict]:
    """Live catalog: [{id, name, pricing, context_length, ...}, ...]."""
    request = urllib.request.Request(url, headers={"User-Agent": "ai-battle-arena/0.1"})
    with urllib.request.urlopen(request, timeout=timeout) as resp:
        return json.loads(resp.read().decode()).get("data", [])


def _price(model: dict, key: str) -> float:
    try:
        return float((model.get("pricing") or {}).get(key, 0) or 0)
    except (TypeError, ValueError):
        return 0.0


def is_router(model: dict) -> bool:
    """Variable-priced router (OpenRouter marks pricing as -1)."""
    return _price(model, "prompt") < 0 or _price(model, "completion") < 0


def is_free(model: dict) -> bool:
    """Free = :free suffix OR zero prompt+completion price (routers excluded)."""
    if is_router(model):
        return False
    if str(model.get("id", "")).endswith(":free"):
        return True
    pricing = model.get("pricing") or {}
    return bool(pricing) and _price(model, "prompt") == 0 \
        and _price(model, "completion") == 0 and _price(model, "request") == 0


def is_chat(model: dict) -> bool:
    """Text-out models only; image/audio/video generators can't fight."""
    arch = model.get("architecture") or {}
    outputs = arch.get("output_modalities")
    if outputs:
        return outputs == ["text"] or is_router(model)
    modality = str(arch.get("modality", ""))
    return not modality or modality.endswith("->text")


def filter_models(
    models: list[dict],
    query: str = "",
    free_only: bool = False,
    limit: int | None = None,
) -> list[dict]:
    """Search chat models by name/id, optionally only free ones."""
    q = query.strip().lower()
    out = []
    for model in models:
        model_id = str(model.get("id", ""))
        if not is_chat(model):
            continue
        if free_only and not is_free(model):
            continue
        haystack = f"{model_id} {model.get('name', '')}".lower()
        if q and q not in haystack:
            continue
        out.append(model)
        if limit and len(out) >= limit:
            break
    return out


def authors(models: list[dict]) -> list[str]:
    """Every AI maker in the catalog: openai, anthropic, google, ..."""
    return sorted(
        {str(m["id"]).split("/")[0] for m in models if "/" in str(m.get("id", ""))}
    )


def fighters_from_catalog(model_ids: list[str], api_key: str) -> list[ProviderBot]:
    """Turn ticked catalog models into fighters on the user's key."""
    if not api_key:
        raise ValueError("Put your OpenRouter key on your device first.")
    # De-duplicate, keep the user's order.
    unique = list(dict.fromkeys(model_ids))
    if len(unique) < 2:
        raise ValueError("Select at least 2 AI fighters.")
    return [
        ProviderBot(
            # Full id as name: two makers can share a model slug, and
            # critique rounds key rivals by name.
            name=model_id.replace(":free", ""),
            model=model_id,
            api_key=api_key,
            endpoint=PRESETS["openrouter"],
        )
        for model_id in unique
    ]
