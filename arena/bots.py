"""Bot implementations for AI Battle Arena.

Two kinds of fighters:
- DemoBot: works instantly, no API key, no cost. Clearly labelled demo.
- OpenRouterBot: a real model reached through OpenRouter's
  OpenAI-compatible chat-completions endpoint. One API key can reach
  models from many providers, so the arena does not need a separate
  account/key for every chatbot.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass


@dataclass
class FighterResult:
    name: str
    model: str
    answer: str = ""
    critique: str = ""
    score: float = 0.0
    error: str = ""

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "model": self.model,
            "answer": self.answer,
            "critique": self.critique,
            "score": round(self.score, 1),
            "error": self.error,
        }


class DemoBot:
    """A deterministic stand-in so the whole fight runs with no key.

    It does NOT pretend to be ChatGPT/Claude/Gemini. It shows the arena
    flow (answer -> attack -> judge) until real models are connected.
    """

    PERSONAS = {
        "Logic Bot": (
            "Break it into parts first. Define what success looks like, "
            "list the constraints, then choose the option that satisfies "
            "the most constraints with the fewest assumptions."
        ),
        "Creative Bot": (
            "Flip the question. Look for the unusual angle nobody else "
            "tries, combine two ideas that do not normally meet, and "
            "prototype the boldest version first."
        ),
        "Practical Bot": (
            "Start with what can be done today, with what you already "
            "have. Smallest useful step first, measure the result, then "
            "improve. No step should need permission or big money."
        ),
        "Skeptic Bot": (
            "Assume the obvious answer is wrong. Ask what could fail, "
            "what evidence would change your mind, and what the hidden "
            "cost is before committing."
        ),
    }

    def __init__(self, name: str):
        self.name = name
        self.model = "demo (no API key)"

    def answer(self, question: str) -> str:
        angle = self.PERSONAS.get(self.name, self.PERSONAS["Logic Bot"])
        return (
            f"My take on \"{question}\":\n"
            f"1. {angle}\n"
            "2. Test it on a small scale before going all in.\n"
            "3. Keep what works, drop what does not, and repeat.\n"
            "(Demo answer - connect real models in .env for a real fight.)"
        )

    def critique(self, question: str, own: str, others: dict[str, str]) -> str:
        names = ", ".join(others) or "the others"
        return (
            f"{names} make fair points, but they skip the hard part: "
            f"proving it works for \"{question}\". My answer is the only "
            "one with a test step built in, so it fails cheap if it fails."
        )

    def judge(self, question: str, fighters: list[FighterResult]) -> str:
        lines = [f"Best answer to \"{question}\", merged from the fight:"]
        for f in fighters:
            if f.answer:
                first = f.answer.splitlines()[1] if len(f.answer.splitlines()) > 1 else f.answer
                lines.append(f"- {f.name}: {first.strip()}")
        lines.append(
            "Verdict: combine the logic, the creative angle and the "
            "practical first step - and let the skeptic check it before "
            "you commit. (Demo judge - a real model judges in live mode.)"
        )
        return "\n".join(lines)


class OpenRouterBot:
    """One real model via OpenRouter. The key stays on the server."""

    ENDPOINT = "https://openrouter.ai/api/v1/chat/completions"

    def __init__(self, model: str, api_key: str, timeout: int = 60):
        self.model = model
        # "google/gemma-4-31b-it:free" -> "gemma-4-31b-it"
        self.name = model.split("/")[-1].replace(":free", "")
        self.api_key = api_key
        self.timeout = timeout

    def _chat(self, system: str, user: str) -> str:
        payload = json.dumps(
            {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
            }
        ).encode()
        request = urllib.request.Request(
            self.ENDPOINT,
            data=payload,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as resp:
                data = json.loads(resp.read().decode())
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode(errors="replace")[:300]
            raise RuntimeError(f"OpenRouter HTTP {exc.code}: {detail}") from exc
        try:
            return data["choices"][0]["message"]["content"].strip()
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError(f"Unexpected OpenRouter response: {str(data)[:300]}") from exc

    def answer(self, question: str) -> str:
        return self._chat(
            "You are a fighter in an AI arena. Give your best, direct, "
            "useful answer. Be specific. No fluff, no disclaimers unless "
            "safety requires one. Use short paragraphs or a short list.",
            question,
        )

    def critique(self, question: str, own: str, others: dict[str, str]) -> str:
        rivals = "\n\n".join(f"--- {name} ---\n{text}" for name, text in others.items())
        return self._chat(
            "You are a fighter in an AI arena, round 2. Attack the rival "
            "answers: name their weakest claim, missing fact or bad "
            "assumption in 2-4 sharp sentences. Then say in one sentence "
            "what your answer got right that theirs missed. Be fair - "
            "concede a point if a rival is genuinely better on it.",
            f"Question: {question}\n\nYour answer:\n{own}\n\nRival answers:\n{rivals}",
        )

    def judge(self, question: str, fighters: list[FighterResult]) -> str:
        transcript = "\n\n".join(
            f"=== {f.name} ===\nANSWER:\n{f.answer}\n\nCRITIQUE OF RIVALS:\n{f.critique}"
            for f in fighters
            if f.answer
        )
        return self._chat(
            "You are the impartial judge of an AI arena. Read every "
            "answer and critique. Reply in exactly this format:\n"
            "WINNER: <fighter name>\n"
            "WHY: <2 sentences>\n"
            "BEST ANSWER:\n<the final merged answer - keep the strongest "
            "points from all fighters, drop anything a critique proved "
            "wrong, and make it directly useful>",
            f"Question: {question}\n\n{transcript}",
        )
