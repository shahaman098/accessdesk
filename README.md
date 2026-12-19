# AccessDesk

**Make an assignment brief clear.** Built for **AccessED Hacks** (December 2026).

**Live demo:** https://shahaman098.github.io/accessdesk/ (works offline after the first load)

![The brief simplifier showing key facts and a checklist](media/2-brief-facts-and-checklist.png)

## The learner, the task, the barrier

- **Learner:** Sam, a first-year student with dyslexia (the same barrier hits students with ADHD,
  a learning disability, or English as an additional language).
- **Task:** start an assignment knowing what to do, how long it must be, and when it is due.
- **Barrier:** briefs are written in dense academic English. Long sentences, terms like
  "critically evaluate" and "inherent trade-offs", and the deadline and penalties buried in the
  middle. Sam reads it three times and still is not sure.

## Before and after (the example brief built into the app)

| | Before | After |
|---|---|---|
| Reading ease (Flesch, 0 to 100, higher is easier) | **28, very hard** | **60, fairly hard** |
| Words with 3+ syllables | 31% | 14% |
| Deadline | inside sentence 6 | "2pm on Friday 15 January 2027" in a Key facts box |
| What to do | spread over 5 sentences | a 6-step checklist Sam can tick off |
| Penalties and cheating rules | sentences 7 and 8 | a separate "Watch out" box |

> **Before:** "Furthermore, you must demonstrate an understanding of the trade-offs inherent in
> the chosen architecture and justify any recommendations with reference to appropriate academic
> literature."
>
> **After:** "Also, you must show you understand the pros and cons that come with the chosen
> architecture. Give reasons for any recommendations using suitable published research (journal
> articles and books)."

Nothing is hidden: **Words to know** lists every academic phrase that was changed and what it
means, so Sam learns the vocabulary instead of losing it.

## What it does

**1. Understand an assignment brief** (the main feature)
- Paste a brief: get **key facts** (deadline, length, weighting), a **checklist** of tasks,
  a **Watch out** box for penalties, a **plain-language version**, and **Words to know**.
- **Listen** to the facts, steps and plain version read aloud.
- Runs entirely in the browser: **nothing pasted leaves the device**, and it **works offline**
  (service worker), so it is usable on a weak connection or an old phone.

**2. Ask an access question**
- Type or speak a question (keeping up with lectures, exam adjustments, English language
  support, internet and devices, captions/BSL, step-free access, quiet spaces, accessible
  formats). Get an answer, in plain language if wanted, and who can help.

**The page adapts to the reader:** text size up to 200%, high contrast, an easier-to-read mode
(wider letter, word and line spacing), all remembered. Skip link, labelled controls, 44px
targets, visible focus, results announced to screen readers, works by keyboard alone.

## Testing evidence

| Check | Result |
|---|---|
| axe-core 4.14 (WCAG 2.2 AA + best practice), default, high contrast, easier-to-read, results shown | **0 violations** in all 4 (43 to 46 rules passed). The first run found 1 serious issue (A+/A− buttons' accessible names did not include their visible text); fixed. |
| Reflow: 200% text at 1280px and 375px wide | no sideways scrolling (the first run found the Words to know grid and the title overflowing on a phone; fixed) |
| Keyboard only | every control reachable in order; skip link first |
| Offline | after one load, with the network cut, both features still work |
| Unit tests (`pytest`) | 36 pass: routing, API, brief simplifier on two differently written briefs, Python and browser routers agree |
| Access questions it was **never tuned on** (`eval/blind_questions.json`) | **13 of 15** routed correctly |

Reproduce: `pytest -q`, `python eval/run_blind.py`, and `eval/a11y_audit.py` (results in
`eval/a11y-results.json`).

## Limitations

- **Rule-based, not AI.** The simplifier uses a glossary of about 70 academic phrases and
  sentence-splitting rules. A brief full of words it does not know gets less simpler; a brief with
  no recognisable date shows "Not found, check the brief". Reading ease is a rough formula, not a
  measure of understanding.
- **Not yet tested with real learners**, and not tested with a real screen reader (VoiceOver or
  NVDA); only automated checks and keyboard testing so far.
- **The access answers are a synthetic corpus** for one imaginary university, not real policy.
  On unseen questions it misses 2 in 15 (it sent "the freshers fair was too much, where can I
  calm down?" to adjustments, and missed a report of racist comments). Real use needs a reviewed
  corpus and a human in the loop for welfare.
- Voice input needs a browser with speech recognition (Chrome, Edge, Safari).

## What was built during the event, and what existed before

- **Pre-existing foundation:** a keyword-routed campus FAQ demo (FastAPI, 5 tests), commit
  `8a24177`, and its first accessible version built on 18 Dec 2026 for another accessibility
  hackathon (commits `bd2d52b`, `f607718`).
- **Built for AccessED (19 to 20 Dec 2026):** the whole assignment-brief simplifier
  (`docs/brief.js`), offline support (`docs/sw.js`), the new learning topics (lecture access,
  English language support, devices and internet), the reworked router scoring, the blind
  evaluation, the accessibility audit and its fixes, and this write-up.

## How it works

| File | Role |
|---|---|
| `docs/brief.js` | Brief simplifier: sentence splitting, glossary, fact extraction, reading-ease measure |
| `docs/router.js` | Access-question router in the browser (same scoring as `app/router.py`) |
| `docs/faq.json` | Generated from `app/faq_data.py` by `scripts/export_faq.py` |
| `docs/index.html`, `docs/sw.js` | The accessible UI and offline cache (GitHub Pages serves `docs/`) |
| `app/main.py` | Optional FastAPI `/api/ask` (with `plain_language`) for integrations |

## Run locally

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --port 8765     # open http://127.0.0.1:8765
pytest -q
```

## Credits

No third-party libraries in the web app. Python: FastAPI, Uvicorn, pytest. Testing: axe-core,
Playwright. Built with AI coding assistance (Claude Code); the glossary, sample briefs and
access answers are synthetic. MIT licence, see [LICENSE](LICENSE).

Built by Aman Kumar Sah (`shahaman098`), Brunel University London.
