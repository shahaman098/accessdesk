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
    swapped = simplify("Critically examine an appropriate theoretical framework.")
    assert "a suitable" in swapped["plain"][0] and "an suitable" not in swapped["plain"][0]
    assert "Hand in by 10am Thurs. 11th Feb." in r["steps"]
    assert r["warnings"] == ["Late work won't be marked."]


def node(expr: str):
    script = f"const B=require('./docs/brief.js');console.log(JSON.stringify({expr}));"
    out = subprocess.run(["node", "-e", script], cwd=ROOT, capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


@pytest.mark.parametrize("phrase,expected", [
    ("2pm on Friday 15 January 2027", "2027-01-15"),
    ("12 noon, 4th March 2027", "2027-03-04"),
    ("April 30, 2027, 23:59", "2027-04-30"),
    ("23:59 on 04/02/2027", "2027-02-04"),      # UK day/month
    ("11:59pm EST on 3/15", "2027-03-15"),       # can only be 15 March
    ("10am Thurs. 11th Feb", "2027-02-11"),      # no year: the next 11 Feb after today
    ("Friday, December 10th by 5pm", "2027-12-10"),  # already passed this year
    ("midnight on the Friday of Week 8", None),  # no day named: the learner types it
    ("31 February 2027", None),
])
def test_deadline_becomes_a_calendar_date(phrase, expected) -> None:
    assert node(f"B.deadlineDate({json.dumps(phrase)}, '2026-12-20')") == expected


def test_plan_spreads_steps_and_puts_hand_in_on_the_due_date() -> None:
    steps = ["Read the rubric.", "Write the plan.", "Draft the essay.", "Hand in your work via the module page."]
    plan = node(f"B.makePlan({json.dumps(steps)}, '2027-01-01', '2027-01-10')")
    assert [p["date"] for p in plan] == ["2027-01-01", "2027-01-04", "2027-01-07", "2027-01-10"]
    assert plan[-1]["step"].startswith("Hand in")
    same_day = node(f"B.makePlan({json.dumps(steps[:2])}, '2027-01-05', '2027-01-05')")
    assert {p["date"] for p in same_day} == {"2027-01-05"} and "hand it in" in same_day[-1]["step"]
    assert node("B.makePlan(['Write it.'], '2027-01-05', '2027-01-01')") == []


def test_plan_calendar_file_is_valid_ics() -> None:
    ics = node("B.planToICS(B.makePlan(['Read the very long marking guide, which explains how marks are given, before starting.'], '2027-01-01', '2027-01-03'))")
    lines = ics.split("\r\n")
    assert lines[0] == "BEGIN:VCALENDAR" and lines[-2] == "END:VCALENDAR"
    assert ics.count("BEGIN:VEVENT") == 2 and "DTSTART;VALUE=DATE:20270103" in ics
    assert all(len(line) <= 75 for line in lines)
    assert "\\," in ics  # commas escaped


def test_words_it_could_not_explain_are_listed() -> None:
    r = simplify("Map your evidence to the NMC Code in your PAD and the relevant proficiencies. "
                 "Read chapter 3 of PSY 101 before Friday 5 March 2027.")
    assert r["check"] == ["NMC", "PAD", "proficiencies"]
    assert r["dueDate"] == "2027-03-05"


def test_plan_puts_before_steps_first() -> None:
    steps = ["Write the essay.", "Before starting, read the marking guide."]
    plan = node(f"B.makePlan({json.dumps(steps)}, '2027-01-01', '2027-01-05')")
    assert plan[0]["step"].startswith("Before")


NUMBERED = """CS 2110 Programming Assignment 4
Due: Tuesday 2/9 at 11:59 PM (Eastern).

What you need to do
1. Accept the GitHub Classroom invite and clone your repo.
2. Implement the Queue class so that all provided tests pass.
3. Tag your final commit as v1.0 and push the tag.

This assignment is worth 8% of your final grade. Submissions that do not compile receive a 0."""


def test_numbered_list_items_stay_whole_and_headings_are_not_steps() -> None:
    r = simplify(NUMBERED)
    assert r["steps"][0] == "Accept the GitHub Classroom invite and clone your repo."
    assert len(r["steps"]) == 3 and not any("What you need to do" in s for s in r["steps"])
    assert "1." not in r["plain"]
    assert r["facts"]["deadline"] == "Tuesday 2/9 at 11:59 PM" and r["dueDate"] == "2027-02-09"  # Tuesday settles 2/9
    assert any("receive a 0" in w for w in r["warnings"])


def test_tolerance_is_not_the_weighting_and_minutes_are_a_length() -> None:
    r = simplify("Length: 3,000 words (±10%).\nValue: one third of the overall module grade.\n"
                 "Upload your report by 4pm on Thursday 25th February.")
    assert r["facts"]["weight"] == "33% (third)"
    v = simplify("Final cut: 3 to 4 minutes including titles. Weighting: 60% of the unit. Deadline: 17:00, 12/03/2027.")
    assert v["facts"]["length"] == "3 to 4 minutes" and v["dueDate"] == "2027-03-12"


def test_exam_date_beats_sign_up_date() -> None:
    r = simplify("Date: Thursday, March 4, 2027, in your time slot.\nSign up for a slot by Monday, March 1.")
    assert r["facts"]["deadline"] == "Thursday, March 4, 2027"


def test_investigation_is_a_task_word_not_a_penalty() -> None:
    r = simplify("A-level Geography: Independent Investigation (NEA)\n\n"
                 "The independent investigation is worth 20% of your A level.\n"
                 "Deadline for the completed investigation: 15/01/2027.")
    assert r["facts"]["weight"] == "20%" and r["warnings"] == []
    assert r["dueDate"] == "2027-01-15"


def test_module_code_title_is_not_a_step() -> None:
    r = simplify("PSYC 3150: Research Methods in Psychology\n\n"
                 "Prepare a full APA-style empirical report of the group experiment.")
    assert r["steps"] == ["Prepare a full APA-style empirical report of the group experiment."]


def test_calendar_files_never_share_event_ids() -> None:
    a = node("B.planToICS(B.makePlan(['Write the essay.'], '2027-01-01', '2027-01-03'))")
    b = node("B.planToICS(B.makePlan(['Build the poster.'], '2027-01-01', '2027-01-09'))")
    uids = lambda ics: {line for line in ics.split("\r\n") if line.startswith("UID:")}
    assert uids(a) and not uids(a) & uids(b)
    assert all(line.endswith("Z") for line in a.split("\r\n") if line.startswith("DTSTAMP:"))


def test_penalty_wording_stays_grammatical_and_keeps_time_zone() -> None:
    r = simplify("Work exceeding the word limit will be penalised in line with Faculty regulations.")
    assert "will lose marks" in r["plain"][0] and r["warnings"]
    r = simplify("Due: Thursday 4/8 at 5:00 PM PT. Submit the poster on Canvas.")
    assert r["facts"]["deadline"].endswith("PT") and r["dueDate"] == "2027-04-08"


def test_a_deadline_that_just_passed_is_not_moved_a_year_ahead() -> None:
    assert node("B.deadlineDate('5pm on 18 December', '2026-12-20')") == "2026-12-18"
    assert node("B.deadlineDate('5pm on 18 October', '2026-12-20')") == "2027-10-18"


def test_practise_the_words_has_one_right_answer_from_the_glossary() -> None:
    r = simplify()
    assert 1 <= len(r["practice"]) <= 4
    meanings = {w["meaning"] for w in r["words"]}
    for q in r["practice"]:
        assert len(q["options"]) == 3 and len(set(q["options"])) == 3
        assert q["options"][q["answer"]] == q["meaning"]
        assert any(q["meaning"] in m for m in meanings)
    assert simplify()["practice"] == r["practice"]  # same brief, same questions
    assert simplify("Hand in your poster on Friday.")["practice"] == []


def test_dense_brief_becomes_separate_steps_and_parts_of_the_work_count() -> None:
    law = simplify(
        'Candidates are required to write an essay addressing the following proposition: "Courts should not make law." '
        "It is incumbent upon candidates to engage critically with at least two jurisdictions and to situate their argument "
        "within the relevant scholarly discourse, having due regard to the referencing conventions. "
        "The essay must be submitted via the VLE by 12:00 on 3 May 2027.")
    assert "You must engage critically with at least two jurisdictions." in law["steps"]
    assert any(s.startswith("Situate your argument within what other scholars have written") for s in law["steps"])
    assert any(s.startswith("Submit the essay via the VLE") for s in law["steps"])
    report = simplify("The Introduction should review at least six sources. Results must report effect sizes. "
                      "After the demo, each member must submit a peer review form. The report should not exceed 3,000 words.")
    assert len(report["steps"]) == 3 and not any("exceed" in s for s in report["steps"])


def test_whole_length_beats_a_part_and_slides_count() -> None:
    assert simplify("Abstract (150 words max). Length: no more than 6 pages.")["facts"]["length"] == "6 pages"
    assert simplify("Write three entries of 800 words each, so 2,400 in total.")["facts"]["length"] == "2,400 words in total"
    assert simplify("Prepare a digital presentation of no more than 12 slides.")["facts"]["length"] == "12 slides"
    assert simplify("Anything over the limit by more than 10% won't be read.")["warnings"]


BIO = (
    "BIO2207 Molecular Ecology - Practical Write-up 3\n\n"
    "This coursework constitutes 25% of the overall module assessment. Students are required to produce a "
    "scientific report (maximum 1,800 words, excluding figure legends and the reference list) analysing the "
    "microsatellite dataset provided on Brightspace.\n\n"
    "You should first familiarise yourself with the dataset and the accompanying R script. Subsequently, "
    "estimate observed and expected heterozygosity for each population and test for deviations from "
    "Hardy-Weinberg equilibrium. The Discussion should interpret your findings in the context of habitat "
    "fragmentation and propose at least one conservation recommendation.\n\n"
    "Figures must be produced in R and appropriately labelled. All sources must be cited using the Harvard system.\n\n"
    "Submit a single PDF to Turnitin by 23:59 on Wednesday 3 February 2027."
)


def test_long_sentence_is_never_split_inside_brackets() -> None:
    r = simplify(BIO)
    for s in r["plain"] + r["steps"]:
        assert s.count("(") == s.count(")"), f"unbalanced brackets: {s!r}"


def test_step_after_a_linking_word_is_kept() -> None:
    steps = " ".join(simplify(BIO)["steps"]).lower()
    assert "heterozygosity" in steps, "'Then, estimate ...' is the main task"


def test_figures_and_sources_rules_are_steps() -> None:
    steps = " ".join(simplify(BIO)["steps"]).lower()
    assert "figures must be produced in r" in steps
    assert "harvard" in steps


def test_thesis_requirement_is_a_step() -> None:
    brief = (
        "For this assignment, you will compose a 4-5 page close reading of a single poem. Your thesis should "
        "advance an arguable claim about how the poem's formal features contribute to its meaning. "
        "The paper is due on Thursday, March 4."
    )
    assert any("thesis" in s.lower() for s in simplify(brief)["steps"])


def test_practice_wrong_choices_never_mean_the_same() -> None:
    q = {p["term"]: p for p in simplify()["practice"]}
    ce = q["critically evaluate"]
    wrong = [o for i, o in enumerate(ce["options"]) if i != ce["answer"]]
    assert "pros and cons" not in wrong, "'pros and cons' reads as a second right answer"
