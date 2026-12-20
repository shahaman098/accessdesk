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
| Deadline | at the end of sentence 6 | "2pm on Friday 15 January 2027" in a Key facts box |
| What to do | spread over 4 sentences | a 6-step checklist Sam can tick off |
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
- Runs entirely in the browser: **nothing pasted is uploaded** (about 50 KB, no external requests), and it **works offline**
  (service worker), so it is usable on a weak connection or an old phone.

**2. Ask an access question**
- Type or speak a question (keeping up with lectures, exam adjustments, English language
  support, internet and devices, captions/BSL, step-free access, quiet spaces, accessible
  formats, health and missed classes, reading load). Get an answer, in plain language if wanted,
  and who to contact. The page never sends anything to anyone: it tells you who can help.

**The page adapts to the reader:** text size up to 200%, high contrast, an easier-to-read mode
(wider letter, word and line spacing), all remembered. Skip link, labelled controls, 44px
targets, visible focus, results announced to screen readers, works by keyboard alone.

## Testing evidence

| Check | Result |
|---|---|
| axe-core 4.10.3 (WCAG 2.2 AA + best practice): empty page, and results shown in default, high-contrast and easier-to-read modes, re-run on 20 Dec | **0 violations** in each (43 to 46 rules passed). The first run found 1 serious issue (A+/A− buttons' accessible names did not include their visible text); fixed. |
| Reflow: 200% text at 1280px and 375px wide | no sideways scrolling (the first run found the Words to know grid and the title overflowing on a phone; fixed) |
| Keyboard only | every control reachable in order; skip link first |
| Offline | after one load, with the network cut, both features still work |
| Unit tests (`pytest`) | 47 pass: routing, API, Python and browser routers agree, the brief simplifier on twelve differently written briefs (including bulleted, lettered, dense and penalty-heavy ones), a check that no answer claims to have sent or flagged anything, that crisis questions get 999 and Samaritans, and that rewording never hides a penalty |
| Briefs written **after** the simplifier was built (now unit tests, so no longer unseen) | first try on 4 new briefs: the deadline was found in only 1 of 4. Then four AI agents acting as independent judges pasted more (a bulleted LMS brief, "03.03.2027 (12:00)", "Due Mon 8 Feb"): the checklist missed bulleted tasks and a "breach … automatic fail" warning was not flagged. Fixed: US, numeric, dotted and abbreviated dates, 24-hour times, "Week 11", "word count: 1,200", "2k words", "two sides of A4", bullets and numbered lists, more warning words. The built-in example's output did not change |
| Round 1 holdout: 5 briefs, run once after the first fixes (`python eval/run_holdout_briefs.py`) | **10 of 11** key facts correct on first run (the miss: the "5:00 PM" was dropped; it now finds the time but adds "AEDT", which the scorer still counts as a miss). Its checklists were weak (0 to 1 steps each), which led to the second round of fixes |
| Round 2 holdout: 4 more briefs written before the code was run on them, scoring deadline, length, weighting, checklist size and Watch out (`python eval/run_holdout_briefs.py eval/holdout_briefs_round2.json`) | **16 of 20** checks passed on first run. Misses: two deadlines lost the time ("23:59 GMT on 9 April 2027" gave "9 April 2027"; "11:59 p.m." lost its last dot (now found in full)), one numbered 3-step list gave 2 steps, and one check is a scoring artefact (the plagiarism warning was found, but already reworded to plain English) |
| Round 3 holdout: 4 more briefs written before the code was run on them (`python eval/run_holdout_briefs.py eval/holdout_briefs_round3.json`) | **12 of 20** on first run: bulleted tasks missed, warnings like "drop one letter grade" not flagged, one weighting wrong ("10%" for "forty per cent"). After fixes: 18 of 20 (the 2 left are how length is written), but only first-run scores count as evidence |
| Round 4 holdout: 4 briefs modelled on what a reviewer broke (dense "Candidates are invited to..." essay, lettered lab sheet, "due 3/15", "Friday of Week 8") | **13 of 21** on first run; raw output committed with timestamp and simplifier hash in `eval/holdout_round4_firstrun.txt`. Rounds 1 to 3 first-run outputs were not saved. After fixes: 21 of 21 |
| Access questions it was **never tuned on** (`eval/blind_questions.json`) | **13 of 15 on first run** (19 Dec, reproducible at `a2a76cc`); 12 of 15 untuned with today's topics (one question was about a removed membership topic); 13 now only because a reviewer flagged the racism miss. The 2 real first-run misses: a sensory question sent to adjustments, and a report of racist comments not recognised. The third, a membership-fee question, is a topic removed on 20 Dec because it is not about learning; it now gets an honest "I can't answer that" (13 of 15 before that change) |

Reproduce: `pytest -q`, `python eval/run_blind.py`, `python eval/run_holdout_briefs.py` (add
`eval/holdout_briefs_round2.json`, `_round3.json` or `_round4.json` for later rounds), and `eval/a11y_audit.py` (results in
`eval/a11y-results.json`).

## Limitations

- **Rule-based, not AI.** The simplifier uses a glossary of about 140 academic phrases and
  sentence-splitting rules. A brief full of words it does not know gets less simpler; a brief with
  no recognisable date shows "Not found, check the brief". Reading ease is a rough formula, not a
  measure of understanding.
- **Not yet tested with real learners**, and not tested with a real screen reader (VoiceOver or
  NVDA); only automated checks and keyboard testing so far.
- **The access answers are a synthetic corpus** for one imaginary university, not real policy.
  On unseen questions it missed 2 in 15 on first run (it sent "the freshers fair was too much, where can I
  calm down?" to adjustments, and missed a report of racist comments). Real use needs a reviewed
  corpus and a human in the loop for welfare.
- **The checklist and Watch out are the weakest parts on unfamiliar briefs.** They rely on recognising
  instruction verbs and warning words; unfamiliar ones are missed, and unknown jargon passes through unchanged.
- Voice input uses the browser's speech service; in Chrome the audio is sent to Google. Typing
  keeps everything on the device, and the page says so next to the microphone button.
- Voice input needs a browser with speech recognition (Chrome, Edge, Safari).

## What was built during the event, and what existed before

- **Pre-existing foundation:** a keyword-routed campus FAQ demo (FastAPI, 5 tests), commit
  `8a24177`, and its first accessible version, AccessDesk, built on 18 Dec 2026 for the
  Hack4Service AcessHack (commits `bd2d52b`, `f607718`). That version already had high contrast,
  easier-to-read spacing, text size buttons, plain-language answers, read-aloud of answers,
  voice input and the skip link.
- **Dates, plainly:** the AccessED rules text gives a build window of 17 October to 20 November
  2026, but the Devpost schedule for this hackathon runs submissions to 20 December 2026 at 22:00
  GMT. All AccessED work was done on 19 and 20 December 2026 (commit `a2a76cc` and later), under
  that Devpost schedule. The campus FAQ router underneath is my own starter that I have reused as
  a base in other hackathon entries; commit `8a24177` is that fork.
- **Built for AccessED (19 to 20 Dec 2026):** the whole assignment-brief simplifier
  (`docs/brief.js`), offline support (`docs/sw.js`), the new learning topics (lecture access,
  English language support, devices and internet), the reworked router scoring, the blind
  evaluation, the four held-out brief rounds, removing the false "flagged / an adviser will
  contact you" answers, the accessibility audit and its fixes, the video and this write-up.
  Reviewed by four AI agents acting as independent judges; built with AI coding assistance
  (Claude Code).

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
