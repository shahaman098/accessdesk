# AccessDesk

Accessible campus help, built for **Hack4Service: AccessHack** (December 2026).

**Live demo:** https://shahaman098.github.io/hack4service-campus-faq-2026/

![AccessDesk answering a step-free access question](media/2-step-free-answer.png)

## Problem

A disabled or neurodivergent student with one simple question (is there step-free access to
tonight's talk? can I get extra exam time? can the workshop have a BSL interpreter?) often has
to work out which of several offices owns it, then wait days for an email reply. Information is
written in dense policy language, and the pages that hold it are rarely built for screen readers,
low vision or dyslexia. Many students give up and simply do not attend.

## What AccessDesk does

- **Ask once, by typing or speaking.** Voice input uses the browser's speech recognition where available.
- **Get a clear answer**, and the request is **passed to the right team** (Disability and
  Neurodiversity Services, the estates access team, the events access coordinator, welfare).
- **Plain-language mode:** every answer has a shorter version with everyday words, for readers
  with dyslexia, learning disabilities, or English as an additional language.
- **Read aloud:** answers can be spoken automatically or on demand.
- **The page adapts to the reader:** text size (up to 200%), high contrast, and an
  easier-to-read mode with wider letter, word and line spacing. Settings are remembered.
- **Built accessibly:** skip link, labelled controls, 44px touch targets, visible focus,
  answers announced through a live region, works by keyboard alone, respects reduced motion.

Topics covered: reasonable adjustments, step-free routes, captions/BSL/hearing loops, quiet
rooms and sensory needs, accessible document formats, membership (with a hardship waiver),
events, room booking and welfare escalation.

## How it works

| Layer | Role |
|-------|------|
| `app/faq_data.py` | Single source corpus: answer, plain-language answer, routing target per topic |
| `app/router.py` | Transparent keyword router (word-start matching), a stand-in for an LLM classifier |
| `docs/router.js` | The same router in the browser, so the site runs on static hosting with no server |
| `docs/faq.json` | Generated from the corpus by `scripts/export_faq.py` |
| `docs/index.html` | The accessible UI (GitHub Pages serves `docs/`) |
| `app/main.py` | FastAPI `/api/ask` (with `plain_language`) for chat widgets, forms or voice lines |

A test checks that the Python and browser routers give the same answer for every sample question.

## Run locally

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --port 8765     # open http://127.0.0.1:8765
pytest -q                            # 20 tests
```

```bash
curl -s -X POST http://127.0.0.1:8765/api/ask -H 'Content-Type: application/json' \
  -d '{"question":"Can I get extra time in exams for dyslexia?","plain_language":true}'
```

## Screenshots

| | |
|---|---|
| ![Home](media/1-home.png) | ![High contrast and plain language](media/3-high-contrast-plain-language.png) |
| ![Step-free answer](media/2-step-free-answer.png) | ![Easier-to-read text and routing details](media/4-readable-text-routing-details.png) |

## Next steps

Swap the keyword router for embeddings plus an LLM constrained to the vetted corpus, connect
routing to real ticket queues, add BSL video answers, and test with disabled students.

## Licence

MIT, see [LICENSE](LICENSE). Answers are a demo corpus for a student society, not official
university policy.

Built by Aman Kumar Sah (`shahaman098`), Brunel University London.
