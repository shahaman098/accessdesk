"""Tests for the browser brief simplifier (docs/brief.js), run through node."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")

ESSAY = (
    "Assessment 1 (Individual Essay, 60% weighting). You are required to critically analyse the "
    "impact of social media on adolescent wellbeing, drawing on a minimum of five peer-reviewed "
    "sources. The essay must be 2500-3000 words in length. Submission deadline: 12 noon, 4th March "
    "2027. Essays submitted after the deadline without an approved extension will be capped at 40%. "
    "Students should ensure that all sources are referenced using the Harvard system."
)


def simplify(text: str | None = None) -> dict:
    arg = "SAMPLE" if text is None else json.dumps(text)
    script = (
        "const {simplifyBrief,SAMPLE}=require('./docs/brief.js');"
        f"console.log(JSON.stringify(simplifyBrief({arg})));"
    )
    out = subprocess.run(["node", "-e", script], cwd=ROOT, capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def test_sample_key_facts() -> None:
    r = simplify()
    assert r["facts"] == {"deadline": "2pm on Friday 15 January 2027", "length": "2,000 words", "weight": "40%"}


def test_sample_steps_and_warnings() -> None:
    r = simplify()
    assert any("hand in your work" in s.lower() for s in r["steps"])
    assert not any("CS2001" in s for s in r["steps"]), "the title is not a step"
    assert any("lose marks" in w for w in r["warnings"])


def test_sample_gets_easier_to_read() -> None:
    r = simplify()
    assert r["after"]["ease"] >= r["before"]["ease"] + 20
    assert r["after"]["longWordShare"] < r["before"]["longWordShare"]


def test_jargon_is_explained_not_hidden() -> None:
    terms = {w["term"] for w in simplify()["words"]}
    assert {"critically evaluate", "plagiarism", "marking rubric"} <= terms


def test_second_brief_style() -> None:
    r = simplify(ESSAY)
    assert r["facts"]["deadline"] == "12 noon, 4th March 2027"
    assert r["facts"]["length"] == "2500-3000 words"
    assert any("make sure" in s.lower() for s in r["steps"])
    assert any("no more than 40%" in w for w in r["warnings"])


def test_empty_and_plain_text_do_not_crash() -> None:
    assert simplify("")["steps"] == []
    r = simplify("Write a short poem about winter.")
    assert r["facts"]["deadline"] is None
    assert r["steps"] == ["Write a short poem about winter."]
