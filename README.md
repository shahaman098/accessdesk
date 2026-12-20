# AccessDesk

**Make an assignment brief clear.** Built for **AccessED Hacks** (December 2026).

**Live demo:** https://shahaman098.github.io/accessdesk/ (works offline after the first load)

![Before: the example brief as written. After: key facts, a checklist and a Watch out box](media/0-before-after.png)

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
  a **Watch out** box for penalties, a **plain-language version**, **Words to know** (every
  phrase it changed, with its meaning) and **Words to check** (abbreviations and long words it
  could not explain; a heuristic, so it can miss some).
- **Plan my time:** spreads the checklist over the days before the hand-in date (both dates
  editable, because a deadline can be misread) and saves it as a calendar file. Made on the
  device; nothing is uploaded.
- **Practise the words:** up to four quick questions on the brief's academic phrases (pick what
  "critically evaluate" means), with instant feedback, so the learner keeps the vocabulary for
  the next brief instead of depending on AccessDesk.
- **Listen** to the facts, steps and plain version read aloud.
- Runs entirely in the browser: **nothing pasted is uploaded** (about 80 KB, no external
  requests), and it **works offline** (service worker), so it is usable on a weak connection or
  an old phone.

**2. Ask an access question**
- Type or speak a question (keeping up with lectures, exam and coursework adjustments, English
  language support, internet and devices, captions/BSL, step-free access, quiet spaces,
  accessible formats, health and missed classes, reading load). Get an answer, in plain language
  if wanted, who can help, and which words it matched on. Typed questions never leave the page.
- A question with any of about 30 crisis phrases ("I feel suicidal", "end it all", "too many
  pills") gets 999 and Samaritans (116 123) first, even when it also mentions exams or lectures.
  Every "I can't answer that" includes both numbers too.

**The page adapts to the reader:** text size up to 200%, high contrast, an easier-to-read mode
(wider letter, word and line spacing), all remembered. Skip link, labelled controls, 44px
targets, visible focus, results announced to screen readers, works by keyboard alone.

## Testing evidence

Everything here can be re-run from this repo. The most important number is the first one: how
the simplifier does on briefs nobody had run it on, scored once.

| Check | Result |
|---|---|
| **Round 6: 8 briefs written by a separate AI agent after the final code was frozen**, scored once (`eval/holdout_round6_firstrun.txt`: timestamp, SHA-1 of the code from `shasum`, raw output; the agent's instructions are in `eval/brief-writer-prompts.md`) | **45 of 52 (87%)** on first run, against the frozen copy `eval/frozen/brief-round6.js`. Reproduce exactly: `BRIEF_JS=./eval/frozen/brief-round6.js python eval/run_holdout_briefs.py eval/holdout_briefs_round6.json`. Two bugs it found were then fixed (the word "investigation" treated as a penalty; a "PSYC 3150: ..." title counted as a step), so today's code scores 47 of 52, which is not evidence. The 5 checks that still fail: a slide count as a length, an abstract's word limit taken as the report's, an architecture brief whose plain version is no easier, and two checklists that miss instructions phrased as "The Introduction should..." or "After the demo, each member must..." |
| Round 5: 6 briefs written by another separate agent against the previous freeze (`eval/holdout_round5_firstrun.txt`, frozen copy `eval/frozen/brief-round5.js`) | **29 of 42** (69%) on first run. Its misses (numbered task lists, "Tuesday 2/9", lengths in minutes, an exam "Date:" line losing to a sign-up date, a "±10%" word-count tolerance taken as the weighting) were then fixed as general rules; it now scores 40 of 42, which is not evidence |
| The 19 Dec version (commit `a2a76cc`), committed before any held-out brief existed, on the 17 briefs of rounds 1 to 4 | **35 of 72**: the honest level of the version we started from. Reproduce: `git worktree add ../base a2a76cc`, copy `eval/holdout_briefs*.json` and `eval/run_holdout_briefs.py` into `../base/eval/`, and run the scorer there |
| Rounds 1 to 4 today (the code was fixed using them, so not evidence) | 10/11, 19/20, 18/20, 20/21. Round 4's own first run (13 of 21) is saved in `eval/holdout_round4_firstrun.txt`. Its one miss today is a better answer: "a 10-minute presentation" is now read as 10 minutes, where the test expected no length |
| axe-core 4.10.3 (WCAG 2.2 AA + best practice): empty page, and results plus a plan shown in default, high-contrast and easier-to-read modes | **0 violations** in each (43 to 46 rules passed), `eval/a11y-results.json` |
| Reflow: 200% text at 1280px and 375px wide | no sideways scrolling (the date fields overflowed on a phone at first; fixed) |
| Keyboard only | every control reachable in order, skip link first; a plan can be made from the keyboard |
| What a screen reader is given (`eval/screen-reader-walkthrough.txt`) | a keyboard-only walk recording role, name and state at every stop from Chromium's accessibility tree, plus live-region messages ("Done. Found 6 steps, deadline 2pm on Friday 15 January 2027"). This is the data VoiceOver and NVDA read, **not** a test with a real screen reader |
| Offline | after one load, with the network cut, both features still work |
| Unit tests (`pytest`) | **73 pass** (the brief tests need Node 18+): routing, API, Python and browser routers agree, crisis phrases beat study topics, the brief simplifier on many differently written briefs, deadline-to-date reading, the plan and its calendar file, a check that no answer claims to have sent or flagged anything, crisis routing |
| Access questions it was **never tuned on** (`eval/blind_questions.json`) | **13 of 15 on first run** (19 Dec, reproducible at `a2a76cc`; misses: a sensory question and a report of racist comments). 12 of 15 untuned with today's topics (one question was about a removed membership topic); 13 now only because a reviewer flagged the racism miss |
| Five AI review sessions (our own agents, not independent people) judging against the four criteria | each checked every claim against the code and tried its own briefs and questions. They found real problems we then fixed: answers telling students their request "has been flagged" when the page never sends anything, and (in the last review) a crisis question that also mentioned exams getting the exam answer instead of 999 and Samaritans. Both now have tests |

Reproduce (needs Node 18+ on the PATH): `pytest -q`, `python eval/run_blind.py`, `python eval/run_holdout_briefs.py eval/holdout_briefs_round6.json`
(or any other round), `python eval/a11y_audit.py` and `python eval/screen_reader_walkthrough.py`
(both need Playwright and the app running; set `ACCESSDESK_URL`).

## Limitations

- **Rule-based, not AI.** The simplifier uses a glossary of about 140 academic phrases and
  pattern rules. On briefs it has never seen, the round 6 score above is the honest level.
  Briefs that are already plain barely change, and reading ease is a rough formula, not a
  measure of understanding.
- **Not yet tested with real learners or a real screen reader** (VoiceOver, NVDA); only the
  automated checks, the keyboard tests and the accessibility-tree walkthrough above.
- **Words to check** is a heuristic (capitalised abbreviations, long words): it can list an
  everyday word or miss a short piece of jargon.
- **Dates:** numeric dates are read as UK day/month unless a weekday or US time zone says
  otherwise or the date is impossible ("3/15"). Deadlines like "Friday of Week 8" give no date,
  so the plan asks the learner to type it. The plan's dates are always editable.
- **The access answers are a synthetic corpus** for one imaginary university, not real policy.
  On unseen questions it missed 2 in 15 on first run. Real use needs a reviewed corpus and a
  human in the loop for welfare.
- Voice input uses the browser's speech service; in Chrome the audio is sent to Google. Typing
  keeps everything on the device, and the page says so next to the microphone button.

## What was built during the event, and what existed before

- **Pre-existing foundation:** a keyword-routed campus FAQ demo (FastAPI, 5 tests), commit
  `8a24177`, and its first accessible version, AccessDesk, built on 18 Dec 2026 for the
  Hack4Service AcessHack (commits `bd2d52b`, `f607718`; never submitted there, as that deadline passed first). That version already had high contrast,
  easier-to-read spacing, text size buttons, plain-language answers, read-aloud of answers,
  voice input and the skip link.
- **Dates, plainly:** the AccessED rules text gives a build window of 17 October to 20 November
  2026, but the Devpost schedule for this hackathon runs submissions to 20 December 2026 at 22:00
  GMT. All AccessED work was done on 19 and 20 December 2026 (commit `a2a76cc` and later), under
  that Devpost schedule. The campus FAQ router underneath is my own starter that I have reused as
  a base in other hackathon entries; commit `8a24177` is that fork.
- **Built for AccessED (19 to 20 Dec 2026):** the whole assignment-brief simplifier
  (`docs/brief.js`), Plan my time and its calendar file, Words to check, Practise the words, offline support (`docs/sw.js`), the new learning topics (lecture access,
  English language support, devices and internet), the reworked router scoring, the blind
  evaluation, the six held-out brief rounds, crisis routing, removing the false "flagged / an
  adviser will contact you" answers, the accessibility audit, the screen-reader walkthrough and
  their fixes, the video and this write-up. Reviewed in five AI judging sessions (our own
  agents), with two more writing the round 5 and 6 briefs (their instructions are in
  `eval/brief-writer-prompts.md`); built with AI coding assistance (Claude Code).

## How it works

| File | Role |
|---|---|
| `docs/brief.js` | Brief simplifier: sentence splitting, glossary, fact extraction, reading-ease measure, deadline-to-date reading, plan and calendar file |
| `docs/router.js` | Access-question router in the browser (same scoring as `app/router.py`) |
| `docs/faq.json` | Generated from `app/faq_data.py` by `scripts/export_faq.py` |
| `docs/index.html`, `docs/sw.js` | The accessible UI and offline cache (GitHub Pages serves `docs/`) |
| `app/main.py` | Optional FastAPI `/api/ask` (with `plain_language`) for integrations |

## Run locally

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt     # the brief tests also need Node 18+
uvicorn app.main:app --port 8765     # open http://127.0.0.1:8765
pytest -q
```

## Credits

No third-party libraries in the web app. Python: FastAPI, Uvicorn, pytest. Testing: axe-core,
Playwright. Demo video narration: Kokoro text-to-speech (a synthetic voice). Built with AI
coding assistance (Claude Code); the glossary, sample briefs and access answers are synthetic. MIT licence, see [LICENSE](LICENSE).

Built by Aman Kumar Sah (`shahaman098`), Brunel University London.
