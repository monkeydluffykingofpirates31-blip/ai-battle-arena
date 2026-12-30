# AI Battle Arena - BYOK design

Your idea, exactly: the user selects the chatbots, puts in their own
API keys, the bots fight, and the judge gives the best output.

## Flow

1. **Select fighters** - tick ChatGPT / Claude / Gemini / Grok / DeepSeek
   / a free local model (Ollama). See `fighters.json.example`.
2. **Put API keys** - one key per provider, or ONE OpenRouter key that
   reaches GPT, Claude, Gemini, Grok and hundreds more.
3. **Keys stay on the user's device** - environment variables for the
   local app, browser storage for a web version. Keys are never sent
   to our server and never committed to GitHub (`.gitignore` blocks
   `.env` and `fighters.json`).
4. **Round 1** - every selected bot answers the same question, in parallel.
5. **Round 2** - every bot attacks the rivals' answers.
6. **Judge** - one bot (or the user) picks the winner and merges the
   best final answer, dropping anything a critique proved wrong.

## Why BYOK is the main way this works

- A ChatGPT Plus / Claude Pro subscription is not an API key. API use
  is billed separately by each provider, so a fight app either brings
  the user's keys (BYOK - user pays providers directly, we pay 0), or
  pays for everyone itself and charges a subscription/credits.
- Automating people's logged-in ChatGPT/Claude websites is the third
  route (browser extensions do side-by-side compare that way), but it
  can break provider terms and get accounts limited or banned, and it
  cannot cleanly run round-2 attacks + a judge.
- Cost of one fight: 4 bots x (answer + critique) + 1 judge = 9 API
  calls, on the user's keys. Free tiers (Gemini, OpenRouter free
  models, local Ollama) make demo fights cost 0.

## Many AI, not a few

Three ways fighters get in, all selectable in one list:

1. **Catalog (hundreds)** - `arena/catalog.py` fetches OpenRouter's
   live model list (474 chat models, 15 free when checked
   2026-12-30). User searches, ticks any of them, one OpenRouter key
   on their device fights them all. No hard-coded model names.
2. **Direct keys (19 presets)** - OpenAI, Anthropic, Gemini, Grok,
   DeepSeek, Mistral, Kimi, Qwen, GLM, plus open-model hosts Groq,
   Together, Fireworks, Cerebras, DeepInfra. Any other
   OpenAI-compatible provider works via a custom `base_url`.
3. **Local, free** - Ollama / LM Studio models on the user's device.

Many fighters fight as a **tournament** (`arena/tournament.py`):
2-6 direct, 7-32 in heats of 4 with winners in a final, cap 32 so
the user's bill stays sane (32 fighters = 89 API calls, shown before
the fight starts).

## Status

Skeleton: `arena/bots.py` (demo + real bots), `arena/engine.py`
(answer -> attack -> judge), `arena/providers.py` (BYOK selection),
`arena/catalog.py` (live many-AI catalog), `arena/tournament.py`
(heats + call estimate) - all tested. Still to build: web UI with
searchable fighter tick-boxes + key fields, app server, tests, README.

## Unslop checklist (learned from @aimn.dev reel, 2026-12-31)
Don't let it look vibe-coded:
1. Line everything up on the same 2-3 edges
2. Every page: title + preview (OG) picture
3. Animations smooth, or none
4. One kind of grey everywhere
5. Button text never breaks into two lines
6. Gradients soft, no visible stripes/banding
7. Slashed zeros in code/IDs (0 vs O)
8. Overlapping fades fade together
9. Readable text contrast on every colour
10. Use existing palette colours, don't invent new ones
11. Keep keyboard focus outline visible
12. No sideways scrolling
13. No thin font weight on small text
14. Errors in words, not just red
15. No layout jumping on phone
16. Coloured elements get coloured shadows
17. Hang quote marks outside the text
