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
