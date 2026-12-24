"""Lessons written in the app: a draft goes in, and out comes a playable lesson or what to fix."""
import pytest

from pfpp.authoring import review
from pfpp.schema import Course, Unit, validate


def step(type, **fields):
    return {"id": f"my-1-{type.replace('_', '-')}", "type": type, **fields}


CODE = step(
    "code", prompt="Set `msg` to the text **up**.", starter='msg = ""', solution='msg = "up"', variables="msg",
    hints=["Text goes in quotes.", ""], alternatives=["msg = 'up'"],
)


def draft(*steps):
    return {"id": "my-1", "title": "Port status", "steps": [*steps, CODE]}


def played(s):
    """The step as the app will play it."""
    out = review(draft(s))
    assert out["problems"] == []
    return out["lesson"]["steps"][0]


def problem(s):
    out = review(draft(s))
    assert out["lesson"] is None and out["python"] == ""
    assert [p["step"] for p in out["problems"]] == [s["id"]]
    return out["problems"][0]["message"]


EXPLAIN = step("explain", text="Ports have a **state**:\n- `up`\n- a < b\n\nThat's it.", example='print("up")')
PREDICT = step("predict", prompt="What does this print?", setup="asn = 65001", code="print(asn + 1)", wrong=["asn1", "650011", ""])
TAP = step("tap_fill", prompt="Print vlan 10.", setup="vlan = 10", code='print(<<f>>"vlan <<{vlan}>>")', extra=["vlan"])
REORDER = step("reorder", prompt="Print up.", lines='a = "up"\n\nprint(a)\n')
BUG = step(
    "spot_bug", prompt="This crashes. Which line?", code='asn = 1\nprint("AS" + asn)', bug_line="2",
    fixed_line='print("AS" + str(asn))', explanation="Text can't be added to a number.",
)
ANOTHER = step(
    "another_way", prompt="Which build the same msg?", setup="asn = 1", target="msg", reference='msg = f"AS{asn}"',
    variants=[{"code": 'msg = "AS" + str(asn)', "why": "str() makes text."}, {"code": 'msg = "AS" + asn', "why": "TypeError."}],
    when_to_use="Use f-strings.",
)


def test_text_becomes_safe_html():
    s = played(EXPLAIN)
    assert s["body"] == "<p>Ports have a <b>state</b>:</p><ul><li><code>up</code></li><li>a &lt; b</li></ul><p>That&#x27;s it.</p>"
    assert s["example_output"] == "up\n"


def test_predict_works_out_the_right_answer_by_running_the_code():
    s = played(PREDICT)
    assert s["options"] == ["650011", "65002", "asn1"]
    assert s["options"][s["answer"]] == "65002"


def test_starting_values_are_always_shown():
    assert played(PREDICT)["given"] == {"Already set for you": "asn = 65001"}


def test_starting_code_may_define_helpers_because_it_is_shown():
    s = played(step("predict", prompt="?", setup="def f():\n    return 1", code="print(f())", wrong=["2"]))
    assert "def f()" in s["given"]["Already set for you"]


def test_tap_fill_turns_marked_pieces_into_blanks():
    s = played(TAP)
    assert s["code"] == 'print({0}"vlan {1}")'
    assert s["answer"] == ["f", "{vlan}"]
    assert sorted(s["tokens"]) == ["f", "vlan", "{vlan}"]


def test_reorder_drops_empty_lines():
    assert played(REORDER)["lines"] == ['a = "up"', "print(a)"]


def test_spot_bug_counts_lines_from_one():
    assert played(BUG)["bug_line"] == 1


def test_another_way_works_out_which_versions_match():
    s = played(ANOTHER)
    assert [v["same"] for v in s["variants"]] == [True, False]
    assert s["result"] == "msg = 'AS1'"


def test_code_checks_come_from_the_solution():
    out = review(draft())
    s = out["lesson"]["steps"][0]
    assert s["checks"] == "check('msg', msg, 'up')\n"
    assert s["prompt"] == "<p>Set <code>msg</code> to the text <b>up</b>.</p>"
    assert s["hints"] == ["Text goes in quotes."]
    assert out["lesson"]["title"] == "Port status"


@pytest.mark.parametrize("s, says", [
    (step("explain", text=" "), "Write the explanation"),
    ({**PREDICT, "prompt": ""}, "Write the question"),
    ({**PREDICT, "code": "x = 1"}, "prints nothing"),
    ({**PREDICT, "code": "print(nope)"}, "NameError"),
    ({**PREDICT, "code": "raise SystemExit"}, "SystemExit"),
    ({**PREDICT, "wrong": []}, "wrong answer"),
    ({**PREDICT, "wrong": ["65002"]}, "same"),
    ({**TAP, "code": "print(1)"}, "<<"),
    ({**TAP, "code": "print(<<f>>'{0}')"}, "{0}"),
    ({**TAP, "extra": ["F"]}, "works too"),
    ({**TAP, "extra": list("abcdefgh")}, "at most"),
    ({**REORDER, "lines": "print(1)"}, "two lines"),
    ({**REORDER, "lines": "a = 1\nb = 2"}, "print something"),
    ({**BUG, "bug_line": "x"}, "line number"),
    ({**BUG, "bug_line": "0"}, "line number"),
    ({**BUG, "bug_line": "9"}, "line number"),
    ({**BUG, "code": 'asn = 1\nprint("AS" + str(asn))'}, "does the same"),
    ({**ANOTHER, "target": "other"}, "other"),
    ({**ANOTHER, "target": ""}, "variable"),
    ({**ANOTHER, "variants": []}, "version"),
    ({**ANOTHER, "variants": [{"code": "msg = 1", "why": ""}]}, "why"),
])
def test_says_what_to_fix(s, says):
    assert says in problem(s)


@pytest.mark.parametrize("change, says", [
    ({"variables": "", "checks": ""}, "at least one"),
    ({"variables": "nope"}, "nope"),
    ({"variables": "not a name"}, "not a name"),
    ({"solution": "msg = object()"}, "own check"),
    ({"solution": "msg ="}, "SyntaxError"),
    ({"starter": 'msg = "up"'}, "Starter already passes"),
    ({"alternatives": ["msg = 1"]}, "Alternative does not pass: msg: got 1, expected 'up'"),
])
def test_says_what_to_fix_in_a_code_step(change, says):
    out = review({"id": "my-1", "title": "T", "steps": [{**CODE, **change}]})
    assert says in out["problems"][0]["message"]


def test_a_lesson_needs_a_title_and_ends_in_code():
    out = review({"id": "my-1", "title": " ", "steps": [EXPLAIN]})
    assert [p["step"] for p in out["problems"]] == ["", ""]
    assert "title" in out["problems"][0]["message"] and "code step" in out["problems"][1]["message"]


def test_messages_leave_out_the_step_id():
    assert "my-1" not in problem({**REORDER, "lines": "print(1)"})


def test_every_broken_step_is_reported_at_once():
    out = review(draft({**PREDICT, "prompt": ""}, {**TAP, "code": ""}))
    assert len(out["problems"]) == 2


def test_the_python_file_holds_the_same_lesson():
    out = review({**draft(EXPLAIN, PREDICT, TAP, REORDER, BUG, ANOTHER), "title": 'Say """hi"""\nand \\ bye'})
    ns = {}
    exec(out["python"], ns)
    lesson = ns["LESSON"]
    assert [s.type for s in lesson.steps] == [s["type"] for s in out["lesson"]["steps"]]
    assert lesson.steps[1].options == out["lesson"]["steps"][1]["options"]
    assert lesson.title == out["lesson"]["title"]
    validate(Course(version=1, units=[Unit(id="u", title="U", host="h", lessons=[lesson])]))


def test_printing_in_a_draft_stays_out_of_the_way(capsys):
    review(draft({**ANOTHER, "reference": 'print("noise")\nmsg = f"AS{asn}"'}))
    assert capsys.readouterr().out == ""
