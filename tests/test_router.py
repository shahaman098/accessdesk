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
    ("How do I join the society and pay the fee?", "membership"),
    ("When is the next workshop event?", "events"),
    ("Can I book a room for our meetup?", "room_booking"),
    ("I need welfare support, something unsafe happened", "welfare"),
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


def test_welfare_escalates() -> None:
    assert route_question("I was harassed and feel unsafe").mock_action == "escalate_priority"


def test_api_plain_language() -> None:
    res = client.post("/api/ask", json={"question": "Is there a quiet room?", "plain_language": True})
    assert res.status_code == 200
    data = res.json()
    assert data["intent"] == "sensory_quiet_space"
    assert data["answer"] == route_question("Is there a quiet room?").plain


def test_api_room_hold() -> None:
    data = client.post("/api/ask", json={"question": "Can I book a room for our meetup?"}).json()
    assert data["intent"] == "room_booking"
    assert data["mock_calendar_hold"]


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
        f"const qs={json.dumps([q for q, _ in CASES])};"
        "console.log(JSON.stringify(qs.map(q=>routeQuestion(q,faq).intent)));"
    )
    out = subprocess.run(["node", "-e", script], cwd=ROOT, capture_output=True, text=True, check=True)
    assert json.loads(out.stdout) == [route_question(q).intent for q, _ in CASES]
