"""The real course: every piece of content is valid and the export is stable."""
import json

from course import COURSE
from pfpp.build import export
from pfpp.schema import validate


def test_the_real_course_validates():
    validate(COURSE)


def test_lesson_one_exists_with_a_permanent_id():
    first = COURSE.units[0].lessons[0]
    assert first.id == "acc-l01"
    assert COURSE.units[0].id == "access"


def test_export_is_json_with_units_lessons_and_steps():
    data = json.loads(export(COURSE))
    assert data["version"] == COURSE.version
    lesson = data["units"][0]["lessons"][0]
    assert lesson["id"] == "acc-l01"
    assert lesson["steps"][-1]["type"] == "code"
    assert {s["type"] for s in lesson["steps"]} >= {"explain", "code"}


def test_explain_examples_ship_with_their_real_output():
    data = json.loads(export(COURSE))
    for unit in data["units"]:
        for lesson in unit["lessons"]:
            for step in lesson["steps"]:
                if step["type"] == "explain" and step.get("example"):
                    assert step["example_output"], step["id"]


def test_export_is_deterministic():
    assert export(COURSE) == export(COURSE)


def test_recall_drills_ship_with_five_levels_each():
    data = json.loads(export(COURSE))
    assert len(data["drills"]) >= 10
    assert all(len(d["levels"]) == 5 for d in data["drills"])
    assert data["drills_unlock_after"] == "access"


def test_every_unit_with_lessons_has_a_test_out_quiz():
    data = json.loads(export(COURSE))
    for unit in data["units"]:
        if unit["lessons"]:
            assert len(unit["quiz"]) >= 4, unit["id"]
            assert any(s["type"] == "code" for s in unit["quiz"]), unit["id"]


def test_the_course_speaks_to_any_network_engineer_not_an_interview_candidate():
    text = export(COURSE).lower()
    for phrase in ("interview", "coreweave", "coderpad", "out loud", "part of the test"):
        assert phrase not in text, phrase


def test_incident_tickets_ship_and_open_after_access():
    data = json.loads(export(COURSE))
    assert data["incidents_unlock_after"] == "access"
    assert len(data["incidents"]) >= 14
    for ticket in data["incidents"]:
        assert "Your job:" in ticket["prompt"] and "The file:" in ticket["prompt"], ticket["id"]
        assert ticket["hints"], ticket["id"]


def _questions(data):
    for unit in data["units"]:
        for lesson in unit["lessons"]:
            yield from (s for s in lesson["steps"] if s["type"] != "explain")
        yield from unit["quiz"]
    for drill in data["drills"]:
        yield from drill["levels"]
    yield from data["rewrites"]


def test_every_question_shows_the_values_it_starts_from():
    for q in _questions(json.loads(export(COURSE))):
        assert bool(q["given"]) == bool(q["setup"]), q["id"]


def test_every_tap_question_explains_the_python_it_relies_on():
    for q in _questions(json.loads(export(COURSE))):
        if q["type"] != "code":
            assert q["note"].strip(), q["id"]


def test_the_msg_question_shows_that_asn_is_a_number():
    q = next(q for q in _questions(json.loads(export(COURSE))) if q["id"] == "acc-l01-another")
    assert "asn = 65001" in "".join(q["given"].values())
    assert q["result"] == "msg = 'spine2 uses AS65001'"


def test_recall_drills_show_the_sample_and_the_answer_it_should_give():
    for drill in json.loads(export(COURSE))["drills"]:
        for level in drill["levels"]:
            assert set(level["given"]) == {"TEXT", "solve(TEXT) should return"}, level["id"]


def test_rewrite_cards_ship_for_every_unit_and_tell_the_learner_what_the_style_looks_like():
    data = json.loads(export(COURSE))
    units_covered = {
        u["id"] for u in data["units"] for s in [s for l in u["lessons"] for s in l["steps"]] + u["quiz"]
        if s["id"] in {r["of"] for r in data["rewrites"]}
    }
    assert units_covered == {u["id"] for u in data["units"] if u["lessons"]}
    for r in data["rewrites"]:
        assert r["type"] == "code"
        assert "<pre>" in r["note"], r["id"]  # an example of the style, so nothing is assumed
        assert r["when_to_use"], r["id"]
        assert r["hints"], r["id"]
