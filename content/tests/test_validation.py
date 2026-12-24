"""Broken content must be caught before it ships."""
import pytest

from pfpp.schema import (
    AnotherWay, Code, ContentError, Course, Drill, Explain, Lab, Lesson, Predict, Reorder, Rewrite, SpotBug, TapFill, Unit,
    Variant, validate,
)


def code_step(**kw):
    base = dict(id="c1", prompt="Make msg.", starter="msg = None\n", solution='msg = "hi"\n', checks='check("msg", msg, "hi")\n')
    base.update(kw)
    return Code(**base)


def course_with(*steps, labs=()):
    lesson = Lesson(id="acc-l01", title="T", minutes=5, steps=list(steps))
    return Course(version=1, units=[Unit(id="access", title="Access", host="acc-01", lessons=[lesson], labs=list(labs))])


def test_a_good_course_validates():
    validate(course_with(Explain(id="e1", body="Hi"), code_step()))


def test_solution_that_fails_its_checks_is_rejected():
    with pytest.raises(ContentError, match="c1.*solution"):
        validate(course_with(code_step(solution='msg = "nope"\n')))


def test_starter_that_already_passes_is_rejected():
    with pytest.raises(ContentError, match="starter"):
        validate(course_with(code_step(starter='msg = "hi"\n')))


def test_alternative_solutions_must_pass_too():
    with pytest.raises(ContentError, match="alternative"):
        validate(course_with(code_step(alternatives=['msg = "no"\n'])))


def test_more_than_three_hints_is_rejected():
    with pytest.raises(ContentError, match="hints"):
        validate(course_with(code_step(hints=["a", "b", "c", "d"])))


def test_every_lesson_ends_with_a_code_step():
    with pytest.raises(ContentError, match="end with a code step"):
        validate(course_with(code_step(), Explain(id="e1", body="Bye")))


def test_ids_are_unique_across_the_course():
    with pytest.raises(ContentError, match="duplicate id"):
        validate(course_with(Explain(id="c1", body="x"), code_step()))


def test_ids_are_slug_shaped():
    with pytest.raises(ContentError, match="id"):
        validate(course_with(Explain(id="Bad ID", body="x"), code_step()))


def test_tap_fill_answers_must_be_tokens_and_match_blanks():
    bad = TapFill(id="t1", prompt="p", code="x = line.{0}()", tokens=["split"], answer=["strip"])
    with pytest.raises(ContentError, match="t1"):
        validate(course_with(bad, code_step()))
    wrong_count = TapFill(id="t2", prompt="p", code="x = line.{0}().{1}()", tokens=["split"], answer=["split"])
    with pytest.raises(ContentError, match="t2"):
        validate(course_with(wrong_count, code_step()))


def test_tap_fill_with_answers_filled_in_must_run():
    bad = TapFill(id="t1", prompt="p", code="x = (1, {0}", tokens=["2"], answer=["2"])
    with pytest.raises(ContentError, match="t1"):
        validate(course_with(bad, code_step()))


def test_predict_answer_must_match_real_output():
    bad = Predict(id="p1", prompt="?", code="print(2 + 2)", options=["4", "22"], answer=1)
    with pytest.raises(ContentError, match="p1"):
        validate(course_with(bad, code_step()))


def test_reorder_needs_at_least_two_lines_and_must_run_in_order():
    with pytest.raises(ContentError, match="r1"):
        validate(course_with(Reorder(id="r1", prompt="p", lines=["x = 1"]), code_step()))
    with pytest.raises(ContentError, match="r2"):
        validate(course_with(Reorder(id="r2", prompt="p", lines=["print(y)", "y = 1"]), code_step()))


def test_spot_bug_line_must_exist_and_the_fix_must_run():
    with pytest.raises(ContentError, match="s1"):
        validate(course_with(SpotBug(id="s1", prompt="p", code="x = 1", bug_line=5, fixed_line="x = 2", explanation="e"), code_step()))
    with pytest.raises(ContentError, match="s2"):
        validate(course_with(SpotBug(id="s2", prompt="p", code="print(y)", bug_line=0, fixed_line="print(z)", explanation="e"), code_step()))


def test_another_way_variants_must_really_match_or_differ():
    lying = AnotherWay(
        id="a1", prompt="p", setup='line = " Et1 up "', target="parts",
        reference="parts = line.strip().split()",
        variants=[Variant(code="parts = line.split('t')", same=True, why="w")],
        when_to_use="w",
    )
    with pytest.raises(ContentError, match="a1"):
        validate(course_with(lying, code_step()))


def test_lab_solution_must_pass_its_tests():
    lab = Lab(id="lab-x", title="X", prompt="p", files={}, starter="def f():\n    pass\n",
              solution="def f():\n    return 1\n", checks='check("f", f(), 2)\n')
    with pytest.raises(ContentError, match="lab-x"):
        validate(course_with(code_step(), labs=[lab]))


def drill(n_levels=5, **kw):
    levels = [code_step(id=f"d1-l{i + 1}") for i in range(n_levels)]
    return Drill(id="d1", title="Drill", levels=levels, **kw)


def test_a_recall_drill_has_exactly_five_levels():
    good = course_with(code_step())
    good.drills, good.drills_unlock_after = [drill()], "access"
    validate(good)
    bad = course_with(code_step())
    bad.drills, bad.drills_unlock_after = [drill(4)], "access"
    with pytest.raises(ContentError, match="5 levels"):
        validate(bad)


def test_drill_levels_are_checked_like_code_steps():
    c = course_with(code_step())
    d = drill()
    d.levels[2] = code_step(id="d1-l3", solution="msg = 1\n")
    c.drills, c.drills_unlock_after = [d], "access"
    with pytest.raises(ContentError, match="d1-l3"):
        validate(c)


def test_drills_unlock_after_a_real_unit():
    c = course_with(code_step())
    c.drills, c.drills_unlock_after = [drill()], "nowhere"
    with pytest.raises(ContentError, match="unlock"):
        validate(c)


def quiz_course(quiz):
    lesson = Lesson(id="acc-l01", title="T", minutes=5, steps=[code_step()])
    return Course(version=1, units=[Unit(id="access", title="Access", host="acc-01", lessons=[lesson], quiz=quiz)])


def predict(i):
    return Predict(id=f"q{i}", prompt="?", code=f"print({i})", options=[str(i), "x"], answer=0)


def test_a_test_out_quiz_validates_its_steps():
    with pytest.raises(ContentError, match="q1"):
        validate(quiz_course([Predict(id="q1", prompt="?", code="print(1)", options=["2", "1"], answer=0)] + [predict(i) for i in range(2, 5)]))


def test_a_test_out_quiz_has_no_explain_steps():
    with pytest.raises(ContentError, match="quiz"):
        validate(quiz_course([Explain(id="e9", body="Hi")] + [predict(i) for i in range(1, 5)]))


def test_a_test_out_quiz_needs_at_least_four_questions():
    with pytest.raises(ContentError, match="at least 4"):
        validate(quiz_course([predict(1), predict(2)]))


def test_quiz_step_ids_count_toward_uniqueness():
    with pytest.raises(ContentError, match="duplicate"):
        validate(quiz_course([predict(1), predict(2), predict(3), code_step()]))


def test_predict_options_must_look_different_on_screen():
    # surrounding spaces don't show on a button, so "  ok " and "ok" look identical
    step = Predict(id="p1", prompt="?", code='print("ok")', options=["ok", "  ok "], answer=0)
    with pytest.raises(ContentError, match="look the same"):
        validate(course_with(step, code_step()))


def test_a_broken_incident_ticket_is_rejected():
    def with_ticket(unlock="access", **kw):
        base = dict(id="inc-x", title="T", prompt="P", files={}, starter="x = 0\n", solution="x = 1\n", checks='check("x", x, 1)\n')
        course = course_with(code_step())
        course.incidents = [Lab(**{**base, **kw})]
        course.incidents_unlock_after = unlock
        return course

    validate(with_ticket())
    with pytest.raises(ContentError, match="inc-x.*solution"):
        validate(with_ticket(solution="x = 2\n"))
    with pytest.raises(ContentError, match="starter"):
        validate(with_ticket(starter="x = 1\n"))
    with pytest.raises(ContentError, match="unlock"):
        validate(with_ticket(unlock="nope"))
    with pytest.raises(ContentError, match="duplicate id"):
        validate(with_ticket(id="c1"))


def test_a_blank_that_a_second_token_also_fits_is_rejected():
    step = TapFill(id="t9", prompt="p", code='for w in ["1", "x"]:\n    try:\n        print(int(w))\n    except ValueError:\n        {0}',
                   tokens=["continue", "break"], answer=["continue"])
    with pytest.raises(ContentError, match="works too"):
        validate(course_with(step, code_step()))


def test_blanks_are_numbered_in_reading_order():
    step = TapFill(id="t9", prompt="p", code="x = 2\n{1} x {0} 1:\n    print(x)", tokens=["!=", "if"], answer=["!=", "if"])
    with pytest.raises(ContentError, match="order they appear"):
        validate(course_with(step, code_step()))


def test_a_reorder_that_prints_nothing_is_rejected():
    with pytest.raises(ContentError, match="must print"):
        validate(course_with(Reorder(id="r9", prompt="p", lines=["a = 1", "b = a"]), code_step()))


def test_setup_with_helper_code_must_say_what_the_learner_sees():
    setup = "def open(name):\n    return None\n"
    with pytest.raises(ContentError, match="given"):
        validate(course_with(code_step(setup=setup)))
    validate(course_with(code_step(setup=setup, given={"a.txt": "hello"})))
def rewrite(**kw):
    base = dict(
        id="rw-c1", of="c1", prompt="Use an f-string.", starter='msg = "h" + "i"\n', solution='x = "i"\nmsg = f"h{x}"\n',
        checks='check("msg", msg, "hi")\n', uses=["an f-string"], when_to_use="Mostly f-strings.",
    )
    base.update(kw)
    return Rewrite(**base)


def course_with_rewrite(**kw):
    course = course_with(code_step())
    course.rewrites = [rewrite(**kw)]
    return course


def test_a_good_rewrite_card_validates():
    validate(course_with_rewrite())


def test_a_rewrite_must_name_an_existing_code_step():
    with pytest.raises(ContentError, match="rw-c1.*nope"):
        validate(course_with_rewrite(of="nope"))


def test_a_rewrite_starts_from_an_answer_that_already_works():
    with pytest.raises(ContentError, match="rw-c1.*starter"):
        validate(course_with_rewrite(starter='msg = "no"\n'))


def test_a_rewrite_must_not_start_in_the_style_it_asks_for():
    with pytest.raises(ContentError, match="starter already passes"):
        validate(course_with_rewrite(starter='msg = f"hi"\n'))


def test_a_rewrite_solution_must_be_in_the_style_it_asks_for():
    with pytest.raises(ContentError, match="rw-c1.*solution"):
        validate(course_with_rewrite(solution='msg = "hi"\n'))


def test_a_rewrite_must_ask_for_a_style():
    with pytest.raises(ContentError, match="rw-c1.*style"):
        validate(course_with_rewrite(uses=[]))
