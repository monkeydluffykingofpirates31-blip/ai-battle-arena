"""Run: python3 -m unittest discover -s tests -v"""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from arena.bots import DemoBot
from arena.catalog import authors, fighters_from_catalog, filter_models, is_free, is_router
from arena.engine import run_battle
from arena.providers import PRESETS, load_fighters
from arena.tournament import estimate_calls, plan_heats

FAKE_CATALOG = [
    {"id": "openai/gpt-x", "name": "GPT X"},
    {"id": "anthropic/claude-x", "name": "Claude X"},
    {"id": "google/gemma-x:free", "name": "Gemma X (free)"},
    {"id": "meta-llama/llama-x:free", "name": "Llama X (free)"},
    {"id": "openrouter/free", "name": "Free Router",
     "pricing": {"prompt": "0", "completion": "0"}},
    {"id": "openrouter/auto", "name": "Auto Router",
     "pricing": {"prompt": "-1", "completion": "-1"}},
    {"id": "google/lyria-x", "name": "Lyria X",
     "architecture": {"output_modalities": ["audio"]}},
]


class TestDemoFight(unittest.TestCase):
    def test_only_best_answer_comes_out(self):
        bots = [DemoBot(n) for n in
                ("Logic Bot", "Creative Bot", "Practical Bot", "Skeptic Bot")]
        result = run_battle("How do I learn coding?", bots)
        self.assertEqual(len(result["fighters"]), 4)
        self.assertIn(result["winner"], [b.name for b in bots])
        self.assertTrue(result["best_answer"])
        self.assertTrue(all(f["critique"] for f in result["fighters"]))

    def test_empty_question_rejected(self):
        with self.assertRaises(ValueError):
            run_battle("  ", [DemoBot("Logic Bot"), DemoBot("Creative Bot")])


class TestCatalog(unittest.TestCase):
    def test_many_ai_filtering(self):
        self.assertEqual(len(filter_models(FAKE_CATALOG, free_only=True)), 3)
        self.assertEqual(len(filter_models(FAKE_CATALOG, "claude")), 1)
        self.assertEqual(authors(FAKE_CATALOG),
                         ["anthropic", "google", "meta-llama", "openai", "openrouter"])
        # Non-chat generators never appear as fighters.
        self.assertEqual(filter_models(FAKE_CATALOG, "lyria"), [])
        self.assertTrue(is_free(FAKE_CATALOG[4]))
        self.assertTrue(is_router(FAKE_CATALOG[5]))
        self.assertFalse(is_free(FAKE_CATALOG[5]))

    def test_fighters_from_catalog_dedupes(self):
        bots = fighters_from_catalog(
            ["openai/gpt-x", "anthropic/claude-x", "openai/gpt-x"], "key")
        self.assertEqual([b.name for b in bots],
                         ["openai/gpt-x", "anthropic/claude-x"])


class TestTournament(unittest.TestCase):
    def test_call_estimates(self):
        self.assertEqual(estimate_calls(4), {"mode": "direct", "heats": 1, "calls": 9})
        self.assertEqual(estimate_calls(20)["calls"], 56)
        self.assertEqual(estimate_calls(32)["calls"], 89)
        with self.assertRaises(ValueError):
            estimate_calls(33)

    def test_heats_are_balanced(self):
        heats = plan_heats([str(i) for i in range(14)])
        self.assertEqual(sorted(len(h) for h in heats), [3, 3, 4, 4])


class TestProviders(unittest.TestCase):
    def test_many_providers(self):
        for name in ("openrouter", "openai", "anthropic", "gemini", "xai",
                     "deepseek", "mistral", "kimi", "qwen", "glm", "groq",
                     "together", "fireworks", "cerebras", "ollama"):
            self.assertIn(name, PRESETS)

    def test_selected_fighters_load_keys_from_device_env(self):
        config = {"fighters": [
            {"name": "ChatGPT", "provider": "openai", "model": "m1",
             "api_key_env": "TEST_OPENAI_KEY", "selected": True},
            {"name": "Gemini", "provider": "gemini", "model": "m2",
             "api_key_env": "TEST_GEMINI_KEY", "selected": True},
            {"name": "Grok", "provider": "xai", "model": "m3",
             "api_key_env": "TEST_XAI_KEY", "selected": False},
        ]}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fighters.json"
            path.write_text(json.dumps(config))
            os.environ["TEST_OPENAI_KEY"] = "x"
            os.environ["TEST_GEMINI_KEY"] = "y"
            try:
                bots = load_fighters(path)
            finally:
                del os.environ["TEST_OPENAI_KEY"], os.environ["TEST_GEMINI_KEY"]
        self.assertEqual([b.name for b in bots], ["ChatGPT", "Gemini"])


if __name__ == "__main__":
    unittest.main()
