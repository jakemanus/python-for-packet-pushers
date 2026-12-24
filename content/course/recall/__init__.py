"""Recall drills as review cards (spec S5).

Each card is one core-recipe task that levels up through 5 levels as you get it right in review:
1 the recipe with blanks, 2 only the step comments, 3 a blank function, 4 the recipe plus a twist,
5 a real-world task (JSON, config checks, bad input, debugging). Carried over from the
CoreWeave prep kit. The Jinja drill waits for a Jinja unit, since Pyodide doesn't ship jinja2.
"""
import contextlib
import html
import io

from pfpp.schema import Code, Drill

from .cw import CW
from .tasks import BOX, LEVEL1, LEVEL2, LEVEL3, STEP5, TASKS
from .twists import TWISTS

FIFTH = [t for t in CW if "jinja" not in t["name"].lower()]


def _expected(task, inp=None):
    ns = {}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(task["solution"], ns)
        return ns["solve"](task["text"] if inp is None else inp)


def _fields(task):
    header = next(l for l in task["text"].splitlines() if l.strip())
    return "  ".join(f"parts[{i}] = {n}" for i, n in enumerate(header.lstrip("# ").split()))


def _checks(task):
    lines = [f'check("the sample TEXT", solve(TEXT), {_expected(task)!r})']
    for inp in task.get("extra", []):
        lines.append(f"check({('edge case ' + repr(inp))!r}, solve({inp!r}), {_expected(task, inp)!r})")
    return "\n".join(lines) + "\n"


def _three(hints):
    """Steps arrive with at most 3 hints: keep the first and last, fold the middle into one."""
    if len(hints) <= 3:
        return list(hints)
    return [hints[0], " ".join(hints[1:-1]), hints[-1]]


def _recipe_hints(task):
    sol = task["solution"].splitlines()
    split_at = next(i for i, l in enumerate(sol) if "parts = line.split()" in l)
    ret_at = next(i for i, l in enumerate(sol) if l.strip().startswith("return"))
    step5 = "\n".join(l for l in sol[split_at + 1:ret_at])
    empty = "[]" if task["kind"] == "collect" else "{}"
    return [
        f"The shape: results = {empty}, loop over text.splitlines(), skip blank lines and the header "
        f"(it starts with {task['skip']!r}), then parts = line.split().",
        f"After split, the fields are: {_fields(task)}",
        f"Step 5, inside the loop after parts = line.split():\n{step5}",
    ]


LEVEL_NOTES = {
    1: "Level 1: fill in the blanks (____) in the recipe.",
    2: "Level 2: only the step comments are left. You write the code.",
    3: "Level 3: a blank function. Write the whole recipe yourself.",
    4: "Level 4: the recipe plus one twist. The hints explain the new piece.",
    5: "Level 5: a real-world task that goes beyond the recipe.",
}


def _step(card, level, task, starter, hints):
    prompt = (
        f"<p><b>{html.escape(task['name'])}</b>. Write <code>solve(text)</code>. {html.escape(task['ask'])}</p>"
        f"<p>{LEVEL_NOTES[level]} The checks call <code>solve(TEXT)</code> with the sample below.</p>"
    )
    return Code(
        id=f"{card}-l{level}", prompt=prompt, starter=starter, solution=task["solution"],
        checks=_checks(task), hints=_three(hints), setup=f"TEXT = {task['text']!r}",
        given={"TEXT": task["text"], "solve(TEXT) should return": repr(_expected(task))},
    )


def _recipe_starter(task, level):
    head = ""
    if level < 3:
        head = f"# After split, the fields are:  {_fields(task)}\n# The header line starts with {task['skip']!r}\n\n"
    body = {1: LEVEL1[task["kind"]], 2: LEVEL2.format(box=BOX[task["kind"]], step5=STEP5[task["kind"]]), 3: LEVEL3}[level]
    return head + body


def _drill(i, task):
    card = f"recall-{i + 1:02d}"
    twist = TWISTS[i % len(TWISTS)]
    fifth = FIFTH[i % len(FIFTH)]
    levels = [_step(card, lv, task, _recipe_starter(task, lv), _recipe_hints(task)) for lv in (1, 2, 3)]
    levels.append(_step(card, 4, twist, LEVEL3, twist["hints"]))
    levels.append(_step(card, 5, fifth, fifth.get("starter", LEVEL3), fifth.get("hints", [])))
    return Drill(id=card, title=task["name"], levels=levels)


DRILLS = [_drill(i, t) for i, t in enumerate(TASKS)]
