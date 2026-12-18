"""Transparent keyword router (stand-in for an LLM classifier + retrieval).

The browser version in `docs/router.js` implements the same scoring so the
static site works with no server. Keywords match at the start of a word, so
"autis" matches "autistic" but "hi" does not match "which".
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from app.faq_data import FAQ_ENTRIES, FaqEntry


@dataclass(frozen=True)
class RouteResult:
    intent: str
    label: str
    confidence: float
    answer: str
    plain: str
    route_to: str
    mock_action: str
    matched_keywords: tuple[str, ...]


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def _matches(question: str, keyword: str) -> bool:
    return re.search(r"\b" + re.escape(keyword), question) is not None


def _score_entry(question: str, entry: FaqEntry) -> tuple[float, tuple[str, ...]]:
    matched = tuple(kw for kw in entry.keywords if _matches(question, kw))
    if not matched:
        return 0.0, ()
    base = len(matched) / max(len(entry.keywords), 1)
    boost = min(0.35, 0.15 * len(matched))
    return min(1.0, base + boost), matched


def _result(entry: FaqEntry, conf: float, matched: tuple[str, ...], answer: str | None = None) -> RouteResult:
    return RouteResult(
        intent=entry.intent,
        label=entry.label,
        confidence=round(conf, 2),
        answer=answer or entry.answer,
        plain=answer or entry.plain,
        route_to=entry.route_to,
        mock_action=entry.mock_action,
        matched_keywords=matched,
    )


def route_question(question: str) -> RouteResult:
    """Pick the best intent for a student question."""
    general = next(e for e in FAQ_ENTRIES if e.intent == "general")
    q = _normalize(question or "")
    if not q:
        return _result(general, 0.2, (), "Please type a question, or press the microphone button and speak.")

    best: tuple[float, FaqEntry | None, tuple[str, ...]] = (0.0, None, ())
    for entry in FAQ_ENTRIES:
        if entry.intent == "general":
            continue
        score, matched = _score_entry(q, entry)
        if score > best[0]:
            best = (score, entry, matched)

    score, entry, matched = best
    if entry is None:
        g_score, g_matched = _score_entry(q, general)
        return _result(general, max(0.25, g_score) if g_matched else 0.3, g_matched)
    return _result(entry, min(0.95, 0.4 + score), matched)
