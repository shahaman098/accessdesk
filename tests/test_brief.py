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


# Briefs in other styles than the built-in sample, so a judge's own brief also works.
US_ESSAY = (
    "ENG 102 Research Essay. This assignment is worth 25% of your final grade. You will write a "
    "1500-2000 word argumentative essay on a contemporary social issue. Your essay must incorporate "
    "a minimum of five scholarly sources, formatted in MLA style. The final draft is due January 29, "
    "2027 by 11:59 PM via Canvas. Late work will be penalized 10% per day."
)
UK_REPORT = (
    "Assessment 1 (Individual Report, 3000 words, 60%). Deadline: 23:59 on 12/02/2027. You are "
    "expected to conduct a comprehensive literature review pertaining to sustainable supply chain "
    "management. The report should be structured in accordance with the template on Brightspace. "
    "Work submitted up to 24 hours late will be capped at 40%."
)
SCHOOL = (
    "Science project: Design an experiment to test how temperature affects the rate at which sugar "
    "dissolves in water. Write a hypothesis, list your variables, record your results in a table and "
    "draw a graph. Hand in your lab report by Friday 5th March."
)


def test_us_style_dates_and_lengths() -> None:
    r = simplify(US_ESSAY)
    assert r["facts"] == {"deadline": "January 29, 2027 by 11:59 PM", "length": "1500-2000 words", "weight": "25%"}
    assert any("include at least five scholarly sources" in s for s in r["steps"])
    assert any("will lose 10%" in w for w in r["warnings"])


def test_numeric_date_24h_time_and_penalty_not_taken_as_weight() -> None:
    r = simplify(UK_REPORT)
    assert r["facts"] == {"deadline": "23:59 on 12/02/2027", "length": "3000 words", "weight": "60%"}
    assert any(s.startswith("You need to do a full literature review") for s in r["steps"])
    assert any("template" in s for s in r["steps"])


def test_instruction_lists_become_separate_steps() -> None:
    steps = simplify(SCHOOL)["steps"]
    assert "List your variables." in steps
    assert "Record your results in a table." in steps
    assert "Draw a graph." in steps
    assert simplify(SCHOOL)["facts"]["deadline"] == "Friday 5th March"


def test_week_number_deadline() -> None:
    r = simplify("Portfolio submission is due in Week 11. The portfolio constitutes 50% of the module grade.")
    assert r["facts"]["deadline"] == "Week 11"
    assert r["facts"]["weight"] == "50%"


# Formats found by the AI-judge reviews on 20 Dec (bullets, dotted and short dates, penalties).
BULLETED = (
    "HIST1203 Source Analysis\nWeighting: 35% of module\nWord count: 1,200 (+/- 10%)\nTasks:\n"
    "• Analyse two primary sources from the reading pack\n• Evaluate the reliability of each\n"
    "Submit via Turnitin by 4 p.m., Thursday 21st January 2027.\n"
    "Breach of the referencing rules will result in an automatic fail."
)


def test_bulleted_brief_with_word_count_and_warning() -> None:
    r = simplify(BULLETED)
    assert r["facts"] == {"deadline": "4 p.m., Thursday 21st January 2027", "length": "1,200 words", "weight": "35%"}
    assert r["steps"][0].startswith("Analyse two primary sources")
    assert any("automatic fail" in w for w in r["warnings"])


def test_penalty_percentage_is_never_the_weighting() -> None:
    r = simplify("This essay counts for a quarter of your final grade. Anything more than 10% over "
                 "the word limit gets capped at 40%. Hand-in date: 03.03.2027 (12:00).")
    assert r["facts"]["weight"] == "25% (quarter)"
    assert r["facts"]["deadline"] == "03.03.2027 (12:00)"
    assert any("capped" in w for w in r["warnings"])
    assert simplify("Due Mon 8 Feb. Use no more than two sides of A4.")["facts"]["deadline"] == "Mon 8 Feb"


DENSE = (
    "Candidates are invited to interrogate the epistemological assumptions underpinning a "
    "contemporary debate, situating their argument within the relevant secondary literature. "
    "It is incumbent upon candidates to engage substantively with at least two monographs. "
    "This essay constitutes one-fifth of the module assessment."
)


def test_dense_academic_brief_gets_easier_and_has_steps() -> None:
    r = simplify(DENSE)
    assert r["after"]["ease"] > r["before"]["ease"] + 5
    assert r["steps"], "the instructions become checklist steps"
    assert r["facts"]["weight"] == "20% (fifth)"
    assert "interrogate" in {w["term"] for w in r["words"]}


def test_lettered_tasks_and_short_us_date() -> None:
    r = simplify("Tasks:\n(a) Measure the period.\n(b) Plot T squared against length.\n(c) Derive g.\n"
                 "Due by 11:59pm EST on 3/15 via Canvas.")
    assert len(r["steps"]) == 3
    assert r["facts"]["deadline"] == "11:59pm EST on 3/15"


def test_rewording_never_turns_a_penalty_into_a_step() -> None:
    r = simplify("Task 2: Produce a business plan. Work submitted late will be capped at a Pass. "
                 "Any malpractice will be reported to the exam board.")
    assert r["steps"] == ["Task 2: Produce a business plan."]
    assert len(r["warnings"]) == 2


def test_glossary_runs_once_and_abbreviations_split_correctly() -> None:
    r = simplify("Use at least five peer-reviewed sources. Follow the code of conduct. "
                 "Hand in by 10am Thurs. 11th Feb. Late work won't be marked.")
    assert r["plain"][0].count("checked by other experts") == 1
    assert "code of do" not in " ".join(r["plain"])
    assert "Hand in by 10am Thurs. 11th Feb." in r["steps"]
    assert r["warnings"] == ["Late work won't be marked."]
