"""Transparent keyword router (stand-in for an LLM classifier + retrieval).

The browser version in `docs/router.js` implements the same scoring so the
static site works with no server. Keywords match at the start of a word, so
"autis" matches "autistic" but "hi" does not match "which".

Scoring: each matched keyword adds 1 (plus 0.2 per extra word in a phrase, so
"accessible toilet" beats "where"). Generic words in WEAK add only 0.4, so a
question is never routed on "where" or "hall" alone when a real topic word
is present. Below MIN_SCORE the question goes to the general answer.

Safety first: if a question contains any entry's `urgent` phrase ("end it all",
"too many pills"), that entry answers before any scoring, so a crisis question
that also mentions exams or lectures still gets 999 and Samaritans first.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from app.faq_data import FAQ_ENTRIES, FaqEntry

WEAK = frozenset({"when", "next", "where", "talk", "hall", "location", "calendar", "notes", "slides", "language", "computer"})
MIN_SCORE = 0.8


@dataclass(frozen=True)
class RouteResult:
    intent: str
    label: str
    confidence: float
    answer: str
    plain: str
    route_to: str
    matched_keywords: tuple[str, ...]


def _normalize(text: str) -> str:
    text = text.strip().lower().replace("\u2019", "'")
    return re.sub(r"\s+", " ", text)


def _matches(question: str, keyword: str) -> bool:
    return re.search(r"\b" + re.escape(keyword), question) is not None


def _weight(keyword: str) -> float:
    if keyword in WEAK:
        return 0.4
    return 1.0 + 0.2 * (len(keyword.split()) - 1)


def _score_entry(question: str, entry: FaqEntry) -> tuple[float, tuple[str, ...]]:
    matched = tuple(kw for kw in entry.keywords if _matches(question, kw))
    return round(sum(_weight(kw) for kw in matched), 4), matched


def _result(entry: FaqEntry, conf: float, matched: tuple[str, ...], answer: str | None = None) -> RouteResult:
    return RouteResult(
        intent=entry.intent,
        label=entry.label,
        confidence=round(conf, 2),
        answer=answer or entry.answer,
        plain=answer or entry.plain,
        route_to=entry.route_to,
        matched_keywords=matched,
    )


def route_question(question: str) -> RouteResult:
    """Pick the best intent for a student question."""
    general = next(e for e in FAQ_ENTRIES if e.intent == "general")
    q = _normalize(question or "")
    if not q:
        return _result(general, 0.2, (), "Please type a question, or press the microphone button and speak.")

    for entry in FAQ_ENTRIES:
        urgent = tuple(kw for kw in entry.urgent if _matches(q, kw))
        if urgent:
            return _result(entry, 0.95, urgent)

    best: tuple[float, FaqEntry | None, tuple[str, ...]] = (0.0, None, ())
    for entry in FAQ_ENTRIES:
        if entry.intent == "general":
            continue
        score, matched = _score_entry(q, entry)
        if score > best[0]:
            best = (score, entry, matched)

    score, entry, matched = best
    if entry is None or score < MIN_SCORE:
        _, g_matched = _score_entry(q, general)
        return _result(general, 0.3, g_matched)
    return _result(entry, min(0.95, 0.35 + 0.2 * score), matched)
