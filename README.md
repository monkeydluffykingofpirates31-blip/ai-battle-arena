# ⚔️ AI Battle Arena

**All AI in one place. They fight. You see only the best answer.**

Select many AI models — GPT, Claude, Gemini, Grok, DeepSeek, Llama,
Qwen, Kimi, Mistral and hundreds more — ask one question, and:

1. **Round 1** — every selected AI answers, in parallel
2. **Round 2** — every AI attacks the rivals' answers
3. **Judge** — picks the winner and merges **one best final answer**

The fight stays hidden unless you open it. Only the best result shows.

## Free

- The app itself is free and open source.
- **Free models are selected by default** (15 free when last checked),
  so a fight can cost ₹0.
- You bring your own key (BYOK): one free OpenRouter key reaches the
  whole catalog — 474 chat models when last checked
  (2026-12-30), fetched live, never hard-coded.
- No key? A clearly-labelled demo fight shows the flow instantly.
- **Premium too:** free is only the default filter. Turn it off to
  select premium models (top GPT / Claude / Gemini / Grok and more)
  and fight them with your own key and credits. Premium calls are
  billed to the user's key, never to the site owner. Note a ChatGPT
  Plus / Claude Pro subscription alone is not API access — premium
  fighters need API credits on the key.

Get a free key: [openrouter.ai](https://openrouter.ai) → sign up →
Settings → API Keys → create key. Paste it in the app. It is stored
only in your browser (if you tick "save") and sent only to
OpenRouter — there is no server of ours to send it to.

> A ChatGPT Plus / Claude Pro subscription is not an API key; API
> billing is separate. That is why this app is BYOK: your keys, your
> device, your bill (₹0 on free models, within free daily limits).

## Run it

```bash
python3 app.py
# open http://localhost:8000
```

Or just open `index.html`, or deploy the folder to GitHub Pages /
Cloudflare Pages — it is a static site, no backend, no build step.

## Many fighters, sane bill

| Fighters | Mode | API calls |
|---|---|---|
| 2–6 | direct fight | 5–13 |
| 12 | tournament, 3 heats + final | 34 |
| 20 | tournament, 5 heats + final | 56 |
| 32 (max) | tournament, 8 heats + final | 89 |

Calls are estimated in the UI before you fight. Free models have a
daily request limit, so a 4-AI free fight (9 calls) is the sweet spot.

## Code layout

```
index.html            the whole web app (catalog, selection, fight, best answer)
app.py                local static server, stdlib only
arena/
  bots.py             demo bots + real model bot (answer / attack / judge)
  engine.py           one fight: answer -> attack -> judge -> best answer
  catalog.py          live many-AI catalog, search, free filter
  providers.py        19 BYOK provider presets + custom endpoints
  tournament.py       heats for 7-32 fighters + call estimates
fighters.json.example select direct-key fighters for the Python engine
tests/test_arena.py   python3 -m unittest discover -s tests -v
```

Direct keys beyond OpenRouter (OpenAI, Anthropic, Gemini, xAI,
DeepSeek, Mistral, Kimi, Qwen, GLM, Groq, Together, Fireworks,
Cerebras, DeepInfra, local Ollama/LM Studio) are supported in
`arena/providers.py`; any OpenAI-compatible provider works via a
custom `base_url`. Keys come from environment variables on your
device — never commit a real key (`.gitignore` blocks `.env` and
`fighters.json`).

## License

MIT

## Support this project

AI Battle Arena is free for everyone — free models, your own key, ₹0 cost
to run. If it helped you, you can support development:

- ⭐ **Star this repo** — helps more people find it (free, 2 seconds)
- ❤️ **Sponsor** — use the Sponsor button at the top of this repo
- 📣 **Share** — send the live demo link to a friend who uses AI chatbots

## Roadmap (earning without charging for the core)

- Free forever: full fight, all free models, premium with your own key
- Later, optional Pro extras (saved history, shareable fight cards, no ads)
  for a small monthly price — core stays free
