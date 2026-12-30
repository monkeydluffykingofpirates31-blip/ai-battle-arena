"""Many fighters without a many-times bill.

A direct fight costs 2 calls per bot (answer + attack) + 1 judge,
and every attack prompt carries every rival answer - so 50 bots in
one ring is slow, costly and unreadable. Instead:

- 2-6 fighters: one direct fight.
- 7-32 fighters: heats of 4. Each heat's winner goes to a final
  fight, and the final judge gives the best answer.
- Over 32: ask the user to trim, or run a bigger bracket on purpose.
"""

from __future__ import annotations

import math

HEAT_SIZE = 4
DIRECT_MAX = 6
TOURNAMENT_MAX = 32


def plan_heats(names: list[str]) -> list[list[str]]:
    """Split fighters into balanced heats (no heat of 1)."""
    if len(names) <= DIRECT_MAX:
        return [list(names)]
    heats_count = math.ceil(len(names) / HEAT_SIZE)
    heats: list[list[str]] = [[] for _ in range(heats_count)]
    for i, name in enumerate(names):  # round-robin keeps heats even
        heats[i % heats_count].append(name)
    return heats


def estimate_calls(fighter_count: int) -> dict:
    """API calls one full fight will make on the user's keys."""
    if fighter_count < 2:
        raise ValueError("Select at least 2 AI fighters.")
    if fighter_count > TOURNAMENT_MAX:
        raise ValueError(
            f"{fighter_count} fighters is a lot - cap is {TOURNAMENT_MAX} "
            "per fight so the bill and wait stay sane."
        )
    heats = plan_heats([str(i) for i in range(fighter_count)])
    if len(heats) == 1:
        return {"mode": "direct", "heats": 1, "calls": 2 * fighter_count + 1}
    heat_calls = sum(2 * len(h) + 1 for h in heats)
    finalists = len(heats)
    return {
        "mode": "tournament",
        "heats": len(heats),
        "finalists": finalists,
        "calls": heat_calls + 2 * finalists + 1,
    }
