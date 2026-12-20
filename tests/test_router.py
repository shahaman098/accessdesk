"""Tests for AccessDesk routing, the API, and the static-site data."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.router import route_question
from scripts.export_faq import OUT, render

ROOT = Path(__file__).resolve().parent.parent
client = TestClient(app)

CASES = [
    ("I'm a wheelchair user. Is there step-free access to the talk?", "step_free_access"),
    ("The lift is broken and I can't use the stairs", "step_free_access"),
    ("Can I get extra time in exams for dyslexia?", "adjustments"),
    ("I'm autistic, can I ask for adjustments?", "adjustments"),
    ("Can you book a BSL interpreter for the workshop?", "communication_access"),
    ("I'm deaf, will the talk have captions?", "communication_access"),
    ("Events get too loud and busy for me. Is there a quiet room?", "sensory_quiet_space"),
    ("Can I get the handbook in large print?", "accessible_formats"),
    ("I have a chronic illness and keep missing seminars", "attendance_health"),
    ("There is too much to read on my reading list", "reading_load"),
    ("I need welfare support, something unsafe happened", "welfare"),
    # Unscripted questions from the 19 Dec review that the first router got wrong.
    ("I use a wheelchair, how do I get into the library?", "step_free_access"),
    ("my lecturer talks too fast and I cant keep up", "lecture_access"),
    ("I have dyslexia and the reading list is overwhelming", "adjustments"),
    ("Can lectures be recorded?", "lecture_access"),
    ("I am blind, how do I read the slides?", "accessible_formats"),
    ("English is not my first language, I dont understand the assignment", "language_support"),
    ("I cant hear in the big lecture hall", "communication_access"),
    ("I get panic attacks in exams", "adjustments"),
    ("Where is the accessible toilet?", "step_free_access"),
    ("My internet is bad at home, can I still do the course?", "digital_access"),
]


# Crisis questions that also name a study topic (found by the 20 Dec review: the topic used to win).
CRISIS_MIXED = [
    "I have been having suicidal thoughts since my exam extension was refused",
    "I'm dyslexic and so stressed about exams I want to end it all",
    "I can't keep up with lectures and keep thinking about ending my life",
    "I took too many pills after my deadline",
    "Nobody on my course would notice if I was gone",
]


@pytest.mark.parametrize("question,intent", CASES)
def test_routes(question: str, intent: str) -> None:
    assert route_question(question).intent == intent


def test_plain_language_differs_and_is_shorter() -> None:
    r = route_question("Can I get extra time in exams for dyslexia?")
    assert r.plain != r.answer
    assert len(r.plain) < len(r.answer)


def test_word_start_matching() -> None:
    # "hi" must not match inside "which"
    assert "hi" not in route_question("which one").matched_keywords


def test_welfare_routes_to_welfare() -> None:
    assert route_question("I was harassed and feel unsafe").intent == "welfare"


def test_crisis_questions_get_urgent_help() -> None:
    for q in ("I feel suicidal", "I want to kill myself", "I want to end it all", "I don't want to be alive anymore", "I'm struggling with my mental health and can't focus on my coursework"):
        r = route_question(q)
        assert r.intent == "mental_health", q
        assert "116 123" in r.answer and "116 123" in r.plain


@pytest.mark.parametrize("question", CRISIS_MIXED)
def test_crisis_words_beat_study_topics(question: str) -> None:
    r = route_question(question)
    assert r.intent == "mental_health", r.intent
    assert r.answer.index("999") < 60  # in the first sentence and "116 123" in r.plain


def test_api_plain_language() -> None:
    res = client.post("/api/ask", json={"question": "Is there a quiet room?", "plain_language": True})
    assert res.status_code == 200
    data = res.json()
    assert data["intent"] == "sensory_quiet_space"
    assert data["answer"] == route_question("Is there a quiet room?").plain


def test_no_answer_claims_something_was_sent() -> None:
    """The page never sends anything, so no answer may say it was flagged or passed on."""
    from app.faq_data import FAQ_ENTRIES
    for e in FAQ_ENTRIES:
        for text in (e.answer, e.plain):
            low = text.lower()
            for claim in ("flagged", "will contact you", "contacts you", "a person will", "sends anything"):
                assert claim not in low, (e.intent, claim)


def test_health_and_site() -> None:
    assert client.get("/health").json() == {"status": "ok"}
    assert "AccessDesk" in client.get("/").text


def test_static_faq_in_sync() -> None:
    assert OUT.read_text(encoding="utf-8") == render(), "run python scripts/export_faq.py"


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_browser_router_matches_python() -> None:
    script = (
        "const {routeQuestion}=require('./docs/router.js');"
        "const faq=require('./docs/faq.json');"
        f"const qs={json.dumps([q for q, _ in CASES] + CRISIS_MIXED)};"
        "console.log(JSON.stringify(qs.map(q=>routeQuestion(q,faq).intent)));"
    )
    out = subprocess.run(["node", "-e", script], cwd=ROOT, capture_output=True, text=True, check=True)
    assert json.loads(out.stdout) == [route_question(q).intent for q in [q for q, _ in CASES] + CRISIS_MIXED]


def test_every_fallback_mentions_emergency_help() -> None:
    general = route_question("tell me something completely unrelated about llamas")
    assert general.intent == "general"
    assert "999" in general.answer and "999" in general.plain
