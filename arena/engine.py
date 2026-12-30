"""The fight itself: answer -> attack -> judge -> best answer."""

from __future__ import annotations

import re
from concurrent.futures import ThreadPoolExecutor

from .bots import FighterResult

STOPWORDS = {
    "the", "a", "an", "is", "are", "to", "of", "in", "on", "for", "and",
    "or", "how", "what", "why", "should", "i", "my", "me", "do", "can",
}


def _score(question: str, answer: str) -> float:
    """Transparent fallback score (0-100) when the judge names no winner.

    Rewards: answering the actual question (keyword overlap), useful
    structure (list/steps), and substance without rambling.
    """
    if not answer:
        return 0.0
    words = re.findall(r"[a-z0-9]+", answer.lower())
    q_words = {w for w in re.findall(r"[a-z0-9]+", question.lower()) if w not in STOPWORDS}
    overlap = len(q_words & set(words)) / max(len(q_words), 1)
    structure = min(len(re.findall(r"(?m)^\s*(?:[-*]|\d+[.)])\s", answer)), 5) / 5
    length = min(len(words), 220) / 220
    return round(100 * (0.45 * overlap + 0.25 * structure + 0.30 * length), 1)


def _parse_judge(text: str, fighters: list[FighterResult]) -> tuple[str, str]:
    """Pull WINNER and BEST ANSWER out of the judge's reply, safely."""
    winner = ""
    match = re.search(r"WINNER:\s*(.+)", text)
    if match:
        named = match.group(1).strip().strip("*` ")
        for f in fighters:
            if f.name.lower() in named.lower() or named.lower() in f.name.lower():
                winner = f.name
                break
    best = text
    match = re.search(r"BEST ANSWER:\s*\n?(.*)", text, re.DOTALL)
    if match and match.group(1).strip():
        best = match.group(1).strip()
    if not winner and fighters:
        winner = max(fighters, key=lambda f: f.score).name
    return winner, best


def run_battle(question: str, bots: list, judge_bot=None) -> dict:
    """Run one full fight and return a JSON-ready dict."""
    question = (question or "").strip()
    if not question:
        raise ValueError("Ask a question first.")
    if len(bots) < 2:
        raise ValueError("An arena needs at least 2 fighters.")

    fighters = [FighterResult(name=b.name, model=b.model) for b in bots]

    # Round 1 - everyone answers the same question, in parallel.
    def _answer(pair):
        bot, fighter = pair
        try:
            fighter.answer = bot.answer(question)
        except Exception as exc:  # one dead model must not kill the fight
            fighter.error = str(exc)
        fighter.score = _score(question, fighter.answer)

    with ThreadPoolExecutor(max_workers=len(bots)) as pool:
        list(pool.map(_answer, zip(bots, fighters)))

    alive = [(b, f) for b, f in zip(bots, fighters) if f.answer]
    if len(alive) < 2:
        errors = "; ".join(f"{f.name}: {f.error}" for f in fighters if f.error)
        raise RuntimeError(f"Not enough fighters answered. {errors}".strip())

    # Round 2 - each fighter attacks the rivals' answers, in parallel.
    def _critique(pair):
        bot, fighter = pair
        others = {f.name: f.answer for _, f in alive if f.name != fighter.name}
        try:
            fighter.critique = bot.critique(question, fighter.answer, others)
        except Exception as exc:
            fighter.critique = f"(critique failed: {exc})"

    with ThreadPoolExecutor(max_workers=len(alive)) as pool:
        list(pool.map(_critique, alive))

    # Final - the judge picks a winner and merges the best answer.
    judge = judge_bot or bots[0]
    try:
        verdict = judge.judge(question, fighters)
    except Exception as exc:
        verdict = f"(judge failed: {exc})"
    winner, best_answer = _parse_judge(verdict, [f for _, f in alive])

    return {
        "question": question,
        "fighters": [f.to_dict() for f in fighters],
        "winner": winner,
        "best_answer": best_answer,
        "judge_raw": verdict,
    }
