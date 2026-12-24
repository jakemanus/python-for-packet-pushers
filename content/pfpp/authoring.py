"""Turn a lesson written in the app into a real one, using the same rules as the course.

The app runs this file (with schema.py, build.py and harness.py) in Pyodide. `review` takes a draft, which
is what the forms in src/author hold, and works out whatever Python can: the right answer to a predict step,
which versions of "another way" match, and the checks for a code step.
"""
from __future__ import annotations

import ast
import contextlib
import dataclasses
import html
import io
import re

from pfpp.build import GIVEN_LABEL, _step_dict
from pfpp.harness import run
from pfpp.schema import (
    AnotherWay, Code, ContentError, Explain, Lesson, Predict, Reorder, SpotBug, TapFill, Variant,
    _outcome, _validate_step, value_of,
)

BLANK = re.compile(r"<<(.+?)>>")
MAX_BLANKS = 4
MAX_PIECES = 8  # every order of the pieces is tried, to be sure only one works


class _Problem(Exception):
    """Something the author has to fix, in words for them."""


def _inline(text):
    parts = re.split(r"`([^`]+)`", text)
    return "".join(
        f"<code>{html.escape(p)}</code>" if i % 2 else re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(p))
        for i, p in enumerate(parts)
    )


def to_html(text):
    """Plain text to the small HTML lessons use: blank lines, "- " lists, `code` and **bold**. All else is escaped."""
    out = []
    for block in re.split(r"\n\s*\n", text.strip()):
        words, items = [], []

        def flush():
            if words:
                out.append(f"<p>{' '.join(words)}</p>")
            if items:
                out.append("<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>")
            words.clear()
            items.clear()

        for line in block.splitlines():
            is_item = line.lstrip().startswith("- ")
            if (is_item and words) or (not is_item and items):
                flush()
            (items if is_item else words).append(_inline(line.strip().removeprefix("- ") if is_item else line.strip()))
        flush()
    return "".join(out)


# ------------------------------------------------------------------ one builder per step type
def _need(draft, field, what):
    text = draft.get(field) or ""
    if not text.strip():
        raise _Problem(what)
    return text


def _filled(items):
    return [i for i in items or [] if i.strip()]


def _question(draft):
    """The parts every question has."""
    setup = (draft.get("setup") or "").rstrip()
    return {
        "id": draft["id"],
        "prompt": _need(draft, "prompt", "Write the question.").strip(),
        "setup": setup,
        "note": to_html(draft.get("note") or ""),
        "given": {GIVEN_LABEL: setup} if setup else {},
    }


def _explain(draft):
    body = to_html(_need(draft, "text", "Write the explanation."))
    return Explain(id=draft["id"], body=body, example=(draft.get("example") or "").rstrip())


def _predict(draft):
    q = _question(draft)
    code = _need(draft, "code", "Write the code to read.").rstrip()
    result = run(code, "", setup=q["setup"])
    if result["error"]:
        raise _Problem(f"The code stops with an error:\n{result['error']['traceback']}")
    right = result["stdout"].strip("\n")
    if not right.strip():
        raise _Problem("The code prints nothing, so there is no answer to pick. Add a print().")
    wrong = [w.strip("\n") for w in _filled(draft.get("wrong"))]
    if not wrong:
        raise _Problem("Add at least one wrong answer.")
    options = sorted([right, *wrong])
    return Predict(code=code, options=options, answer=options.index(right), **q)


def _tap_fill(draft):
    q = _question(draft)
    marked = _need(draft, "code", "Write the code, with << >> around each piece to leave out.").rstrip()
    clash = re.search(r"\{\d+\}", marked)
    if clash:
        raise _Problem(f"The code can't contain {clash.group()}: the app uses that for blanks. Use a named variable instead.")
    answer = BLANK.findall(marked)
    if not answer:
        raise _Problem("Put << >> around at least one piece of the code to make it a blank.")
    tokens = sorted([*answer, *(t.strip() for t in _filled(draft.get("extra")))])
    if len(answer) > MAX_BLANKS or len(tokens) > MAX_PIECES:
        raise _Problem(f"Use at most {MAX_BLANKS} blanks and {MAX_PIECES} pieces in all.")
    numbers = iter(range(len(answer)))
    return TapFill(code=BLANK.sub(lambda _: "{%d}" % next(numbers), marked), tokens=tokens, answer=answer, **q)


def _reorder(draft):
    lines = [line.rstrip() for line in (draft.get("lines") or "").splitlines() if line.strip()]
    return Reorder(lines=lines, **_question(draft))


def _spot_bug(draft):
    q = _question(draft)
    code = _need(draft, "code", "Write the code with the bug in it.").rstrip()
    lines = code.splitlines()
    number = (draft.get("bug_line") or "").strip()
    if not re.fullmatch(r"[0-9]{1,4}", number) or not 1 <= int(number) <= len(lines):
        raise _Problem(f"Give the line number of the bug, from 1 to {len(lines)}.")
    index = int(number) - 1
    step = SpotBug(
        code=code, bug_line=index, fixed_line=_need(draft, "fixed_line", "Write the fixed line.").rstrip(),
        explanation=_need(draft, "explanation", "Explain what was wrong.").strip(), **q,
    )
    fixed = _outcome("\n".join([*lines[:index], step.fixed_line, *lines[index + 1:]]), q["setup"])
    if fixed is not None and fixed == _outcome(code, q["setup"]):
        raise _Problem("The code does the same with and without the fix, so there is no bug to find.")
    return step


def _another_way(draft):
    q = _question(draft)
    target = _need(draft, "target", "Name the variable that every version should set.").strip()
    if not target.isidentifier():
        raise _Problem(f"{target} is not a variable name.")
    reference = _need(draft, "reference", "Write the code to compare with.").rstrip()
    ran, wanted = value_of(q["setup"], reference, target)
    if ran and wanted is None:
        raise _Problem(f"The code to compare with never sets {target}.")
    variants = []
    for v in draft.get("variants") or []:
        code = (v.get("code") or "").rstrip()
        if not code.strip():
            continue
        why = _need(v, "why", f"Say why this version is the same or different:\n{code}").strip()
        ok, value = value_of(q["setup"], code, target)
        variants.append(Variant(code=code, same=ok and value == wanted, why=why))
    if not variants:
        raise _Problem("Add at least one version to compare.")
    return AnotherWay(target=target, reference=reference, variants=variants, when_to_use=(draft.get("when_to_use") or "").strip(), **q)


def _check_lines(names, solution, setup):
    """One check per variable, expecting whatever the solution leaves in it."""
    out = ""
    for name in names:
        if not name.isidentifier():
            raise _Problem(f"{name} is not a variable name. Separate names with commas.")
        ran, value = value_of(setup, f"{solution}\n{name}", name)
        if not ran:
            # tell a missing variable from a solution that doesn't run at all
            if value_of(setup, solution, name)[0]:
                raise _Problem(f"The solution never sets {name}.")
            return ""  # validation runs the solution next, and says what went wrong
        try:
            plain = ast.literal_eval(repr(value)) == value
        except (ValueError, SyntaxError):
            plain = False
        if not plain:
            raise _Problem(f"{name} isn't plain data such as text, numbers, lists or dicts, so write your own check for it.")
        out += f"check({name!r}, {name}, {value!r})\n"
    return out


def _code(draft):
    q = _question(draft)
    q["prompt"] = to_html(q["prompt"])  # the one prompt the app shows as HTML
    solution = _need(draft, "solution", "Write the solution.").rstrip()
    names = [n.strip() for n in (draft.get("variables") or "").split(",") if n.strip()]
    own = (draft.get("checks") or "").strip()
    if not names and not own:
        raise _Problem("Name at least one variable to check, or write your own check.")
    checks = _check_lines(names, solution, q["setup"]) + (own + "\n" if own else "")
    return Code(
        starter=(draft.get("starter") or "").rstrip(), solution=solution, checks=checks,
        hints=[h.strip() for h in _filled(draft.get("hints"))], alternatives=[a.rstrip() for a in _filled(draft.get("alternatives"))], **q,
    )


BUILDERS = {
    "explain": _explain, "predict": _predict, "tap_fill": _tap_fill, "reorder": _reorder,
    "spot_bug": _spot_bug, "another_way": _another_way, "code": _code,
}


# ------------------------------------------------------------------ the Python file
def _source(value, indent=""):
    inner = indent + "    "
    if isinstance(value, str) and "\n" in value.rstrip("\n"):
        return "(\n" + "".join(f"{inner}{line!r}\n" for line in value.splitlines(keepends=True)) + f"{indent})"
    if isinstance(value, list) and value:
        return "[\n" + "".join(f"{inner}{_source(v, inner)},\n" for v in value) + f"{indent}]"
    if dataclasses.is_dataclass(value):
        out = f"{type(value).__name__}(\n"
        for f in dataclasses.fields(value):
            current = getattr(value, f.name)
            default = f.default_factory() if f.default_factory is not dataclasses.MISSING else f.default
            if f.init and current != default:
                out += f"{inner}{f.name}={_source(current, inner)},\n"
        return out + f"{indent})"
    return repr(value)


def to_python(lesson):
    """The lesson as a file for content/course/<unit>/."""
    names = sorted({type(s).__name__ for s in lesson.steps} | {"Lesson"} | ({"Variant"} if any(isinstance(s, AnotherWay) for s in lesson.steps) else set()))
    return f"# Written in the app: {lesson.title}\nfrom pfpp.schema import {', '.join(names)}\n\nLESSON = {_source(lesson)}\n"


# ------------------------------------------------------------------ the whole draft
def _build(draft):
    if draft.get("type") not in BUILDERS:
        raise _Problem(f"This version of the app doesn't know the step type {draft.get('type')!r}.")
    step = BUILDERS[draft["type"]](draft)
    _validate_step(step)
    return step


def review(draft):
    """{"problems": [{"step", "message"}], "lesson", "python"}. The lesson is only there once nothing is wrong."""
    problems, steps = [], []
    title = " ".join((draft.get("title") or "").split())
    drafts = draft.get("steps") or []
    if not title:
        problems.append({"step": "", "message": "Give the lesson a title."})
    if not drafts or drafts[-1].get("type") != "code":
        problems.append({"step": "", "message": "End the lesson with a code step, so it finishes with writing real Python."})
    with contextlib.redirect_stdout(io.StringIO()):
        for d in drafts:
            try:
                steps.append(_build(d))
            except _Problem as exc:
                problems.append({"step": d["id"], "message": str(exc)})
            except ContentError as exc:
                message = str(exc).removeprefix(f"{d['id']}: ")
                problems.append({"step": d["id"], "message": message[:1].upper() + message[1:]})
            except (Exception, SystemExit) as exc:  # the author's code can raise anything
                problems.append({"step": d["id"], "message": f"The code stops with {type(exc).__name__}: {exc}"})
        if problems:
            return {"problems": problems, "lesson": None, "python": ""}
        lesson = Lesson(id=draft["id"], title=title, minutes=len(steps), steps=steps)
        playable = {"id": lesson.id, "title": title, "minutes": lesson.minutes, "steps": [_step_dict(s) for s in steps]}
    return {"problems": [], "lesson": playable, "python": to_python(lesson)}
