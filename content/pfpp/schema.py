"""Course content model and validation.

Units > Lessons > Steps, plus Labs. Every id is permanent: learner progress
is stored against it, so never rename or reuse one.
"""
from __future__ import annotations

import contextlib
import io
import itertools
import os
import re
import tempfile
import warnings
from dataclasses import dataclass, field
from pathlib import Path
from typing import Union

from pfpp.harness import STYLES, fresh_simulators, run, simulate

ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
BLANK_RE = re.compile(r"\{(\d+)\}")
MAX_HINTS = 3

# Pretend versions of libraries that need a network, one file each. They ship inside course.json.
SIMULATED = {p.stem: p.read_text(encoding="utf-8") for p in sorted((Path(__file__).resolve().parent.parent / "sim").glob("*.py"))}
simulate(SIMULATED)


class ContentError(Exception):
    """Raised when a piece of content is broken."""


# ------------------------------------------------------------------ steps
@dataclass
class Explain:
    id: str
    body: str  # small subset of HTML: <p>, <code>, <b>, <ul>/<li>
    example: str = ""  # runnable code; its real output is captured at export
    type: str = field(default="explain", init=False)


@dataclass
class TapFill:
    id: str
    prompt: str
    code: str  # blanks are {0}, {1}, ...
    tokens: list[str]
    answer: list[str]
    setup: str = ""
    note: str = ""  # the Python rules the question relies on (small HTML), shown above it
    given: dict[str, str] = field(default_factory=dict)  # label -> text shown instead of the raw setup
    type: str = field(default="tap_fill", init=False)


@dataclass
class Reorder:
    id: str
    prompt: str
    lines: list[str]  # in the correct order; the app shuffles them
    setup: str = ""
    note: str = ""  # the Python rules the question relies on (small HTML), shown above it
    given: dict[str, str] = field(default_factory=dict)  # label -> text shown instead of the raw setup
    type: str = field(default="reorder", init=False)


@dataclass
class Predict:
    id: str
    prompt: str
    code: str
    options: list[str]
    answer: int
    setup: str = ""
    note: str = ""  # the Python rules the question relies on (small HTML), shown above it
    given: dict[str, str] = field(default_factory=dict)  # label -> text shown instead of the raw setup
    type: str = field(default="predict", init=False)


@dataclass
class SpotBug:
    id: str
    prompt: str
    code: str
    bug_line: int  # 0-based
    fixed_line: str
    explanation: str
    setup: str = ""
    note: str = ""  # the Python rules the question relies on (small HTML), shown above it
    given: dict[str, str] = field(default_factory=dict)  # label -> text shown instead of the raw setup
    type: str = field(default="spot_bug", init=False)


@dataclass
class Variant:
    code: str
    same: bool
    why: str


@dataclass
class AnotherWay:
    id: str
    prompt: str
    setup: str
    target: str  # the variable every version should produce
    reference: str
    variants: list[Variant]
    when_to_use: str
    note: str = ""  # the Python rules the question relies on (small HTML), shown above it
    given: dict[str, str] = field(default_factory=dict)  # label -> text shown instead of the raw setup
    type: str = field(default="another_way", init=False)


@dataclass
class Code:
    id: str
    prompt: str
    starter: str
    solution: str
    checks: str
    hints: list[str] = field(default_factory=list)
    alternatives: list[str] = field(default_factory=list)  # other correct answers, shown after passing
    setup: str = ""
    note: str = ""  # the Python rules the question relies on (small HTML), shown above it
    given: dict[str, str] = field(default_factory=dict)  # label -> text shown instead of the raw setup
    type: str = field(default="code", init=False)


Step = Union[Explain, TapFill, Reorder, Predict, SpotBug, AnotherWay, Code]


# ------------------------------------------------------------------ structure
@dataclass
class Lesson:
    id: str
    title: str
    minutes: int
    steps: list[Step]


@dataclass
class Lab:
    id: str
    title: str
    prompt: str
    files: dict[str, str]
    starter: str
    solution: str
    checks: str
    hints: list[str] = field(default_factory=list)


@dataclass
class Unit:
    id: str
    title: str
    host: str  # the device name on the skill map, e.g. acc-01
    lessons: list[Lesson]
    labs: list[Lab] = field(default_factory=list)
    # Test-out quiz: pass it to skip the unit's lessons. Questions only, no explain steps.
    quiz: list[Step] = field(default_factory=list)


@dataclass
class Drill:
    """A recall drill: one card in review that levels up through 5 levels, each a code step with less help."""
    id: str
    title: str
    levels: list[Code]


@dataclass
class Rewrite:
    """A review card: an old code step's answer, already working, to write again in another style."""
    id: str
    of: str  # the code step it belongs to
    prompt: str
    starter: str  # an answer that works, in the old style
    solution: str
    checks: str  # what the code must do; the style is checked on top
    when_to_use: str  # shown after passing
    uses: list[str] = field(default_factory=list)  # names from harness.STYLES
    avoids: list[str] = field(default_factory=list)
    hints: list[str] = field(default_factory=list)
    setup: str = ""
    note: str = ""
    given: dict[str, str] = field(default_factory=dict)

    def step(self) -> Code:
        """The code step the learner plays."""
        checks = self.checks.rstrip("\n") + f"\ncheck_style(uses={self.uses!r}, avoids={self.avoids!r})\n"
        return Code(
            id=self.id, prompt=self.prompt, starter=self.starter, solution=self.solution, checks=checks,
            hints=self.hints, setup=self.setup, note=self.note, given=self.given,
        )


DRILL_LEVELS = 5
QUIZ_MIN_STEPS = 4


@dataclass
class Course:
    version: int
    units: list[Unit]
    drills: list[Drill] = field(default_factory=list)
    drills_unlock_after: str = ""  # unit id: drills join review once this unit is finished
    rewrites: list[Rewrite] = field(default_factory=list)
    # Daily incident tickets, one a day in turn. Same shape as a lab, solvable with the unit below alone.
    incidents: list[Lab] = field(default_factory=list)
    incidents_unlock_after: str = ""  # unit id: tickets open once this unit is finished


# ------------------------------------------------------------------ validation
def _fail(item_id, why):
    raise ContentError(f"{item_id}: {why}")


@contextlib.contextmanager
def _in_dir_with(files):
    old = os.getcwd()
    with tempfile.TemporaryDirectory() as tmp:
        for name, text in files.items():
            with open(os.path.join(tmp, name), "w", encoding="utf-8", newline="") as fh:
                fh.write(text)
        os.chdir(tmp)
        try:
            yield
        finally:
            os.chdir(old)


def value_of(setup, code, target):
    ns: dict = {}
    fresh_simulators()
    try:
        exec(setup, ns)
        exec(code, ns)
    except Exception as exc:  # a variant that raises is "not the same"
        return False, type(exc).__name__
    return True, ns.get(target)


def _check_runnable(item_id, what, code, checks, setup="", files=None):
    with _in_dir_with(files or {}):
        result = run(code, checks, setup=setup)
    if not result["ok"]:
        detail = result["error"]["traceback"] if result["error"] else "; ".join(
            f"{c['name']}: got {c['got']}, expected {c['expected']}" for c in result["checks"] if not c["passed"]
        )
        _fail(item_id, f"{what} does not pass: {detail}")
    return result


def _outcome(code, setup):
    """What a learner can tell apart: the printed output, or the final variables when nothing is printed."""
    ns: dict = {}
    fresh_simulators()
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out), warnings.catch_warnings():
            warnings.simplefilter("ignore")
            exec(setup, ns)
            exec(code, ns)
    except Exception:
        return None
    return out.getvalue() or repr({k: v for k, v in ns.items() if k != "__builtins__" and not callable(v)})


def _check_only_one_answer(step):
    def fill(tokens):
        return BLANK_RE.sub(lambda m: tokens[int(m.group(1))], step.code)

    wanted = _outcome(fill(step.answer), step.setup)
    for tokens in itertools.permutations(step.tokens, len(step.answer)):
        if list(tokens) != step.answer and _outcome(fill(tokens), step.setup) == wanted:
            _fail(step.id, f"{list(tokens)} works too, but would be marked wrong")


def _validate_step(step):
    sid = step.id
    if getattr(step, "setup", "") and not step.given and re.search(r"^\s*(def|class) ", step.setup, re.M):
        _fail(sid, "setup has helper code in it: use given to say what the learner should see instead")
    if isinstance(step, Explain):
        if not step.body.strip():
            _fail(sid, "explain step needs a body")
        if step.example:
            _check_runnable(sid, "example", step.example, "")
    elif isinstance(step, TapFill):
        blanks = sorted({int(n) for n in BLANK_RE.findall(step.code)})
        if blanks != list(range(len(step.answer))):
            _fail(sid, f"blanks {blanks} do not match {len(step.answer)} answers")
        for a in step.answer:
            if a not in step.tokens:
                _fail(sid, f"answer {a!r} is not one of the tokens")
        if [int(n) for n in BLANK_RE.findall(step.code)] != blanks:
            _fail(sid, "number the blanks in the order they appear: the app fills them in that order")
        filled = BLANK_RE.sub(lambda m: step.answer[int(m.group(1))], step.code)
        _check_runnable(sid, "code with answers filled in", filled, "", setup=step.setup)
        _check_only_one_answer(step)
    elif isinstance(step, Reorder):
        if len(step.lines) < 2:
            _fail(sid, "reorder needs at least two lines")
        result = _check_runnable(sid, "lines in order", "\n".join(step.lines), "", setup=step.setup)
        if not result["stdout"].strip():
            _fail(sid, "reorder must print something: the app grades other orders by their output")
    elif isinstance(step, Predict):
        if not 0 <= step.answer < len(step.options):
            _fail(sid, "answer index out of range")
        shown = [" ".join(o.split()) for o in step.options]  # how options look once rendered
        if len(set(shown)) != len(shown):
            _fail(sid, "two options look the same on screen (they differ only in spaces)")
        result = _check_runnable(sid, "code", step.code, "", setup=step.setup)
        if result["stdout"].strip() != step.options[step.answer].strip():
            _fail(sid, f"real output {result['stdout'].strip()!r} is not option {step.answer}")
    elif isinstance(step, SpotBug):
        lines = step.code.splitlines()
        if not 0 <= step.bug_line < len(lines):
            _fail(sid, "bug_line is outside the code")
        fixed = lines[:]
        fixed[step.bug_line] = step.fixed_line
        _check_runnable(sid, "fixed code", "\n".join(fixed), "", setup=step.setup)
    elif isinstance(step, AnotherWay):
        ok, ref = value_of(step.setup, step.reference, step.target)
        if not ok:
            _fail(sid, f"reference raises {ref}")
        for v in step.variants:
            ran, val = value_of(step.setup, v.code, step.target)
            matches = ran and val == ref
            if matches != v.same:
                _fail(sid, f"variant {v.code!r} is marked same={v.same} but it {'matches' if matches else 'differs'}")
    elif isinstance(step, Code):
        if len(step.hints) > MAX_HINTS:
            _fail(sid, f"at most {MAX_HINTS} hints")
        _check_runnable(sid, "solution", step.solution, step.checks, setup=step.setup)
        for alt in step.alternatives:
            _check_runnable(sid, "alternative", alt, step.checks, setup=step.setup)
        if run(step.starter, step.checks, setup=step.setup)["ok"]:
            _fail(sid, "starter already passes its checks")
    else:
        _fail(getattr(step, "id", "?"), f"unknown step type {type(step).__name__}")


def _validate_lab(lab):
    if len(lab.hints) > MAX_HINTS:
        _fail(lab.id, f"at most {MAX_HINTS} hints")
    _check_runnable(lab.id, "solution", lab.solution, lab.checks, files=lab.files)
    with _in_dir_with(lab.files):
        if run(lab.starter, lab.checks)["ok"]:
            _fail(lab.id, "starter already passes its checks")


def validate(course: Course) -> None:
    """Raise ContentError on the first broken piece of content."""
    seen: set[str] = set()

    def claim(item_id):
        if not ID_RE.match(item_id):
            _fail(item_id, "id must be lowercase letters, digits and dashes")
        if item_id in seen:
            _fail(item_id, "duplicate id")
        seen.add(item_id)

    for unit in course.units:
        claim(unit.id)
        for lesson in unit.lessons:
            claim(lesson.id)
            if not lesson.steps or not isinstance(lesson.steps[-1], Code):
                _fail(lesson.id, "every lesson must end with a code step")
            for step in lesson.steps:
                claim(step.id)
                _validate_step(step)
        if unit.quiz:
            if len(unit.quiz) < QUIZ_MIN_STEPS:
                _fail(unit.id, f"a test-out quiz needs at least {QUIZ_MIN_STEPS} questions")
            for step in unit.quiz:
                claim(step.id)
                if isinstance(step, Explain):
                    _fail(step.id, "a test-out quiz asks questions only, no explain steps")
                _validate_step(step)
        for lab in unit.labs:
            claim(lab.id)
            _validate_lab(lab)

    if course.drills and course.drills_unlock_after not in {u.id for u in course.units}:
        _fail("drills", f"drills_unlock_after must name a unit, not {course.drills_unlock_after!r}")
    for d in course.drills:
        claim(d.id)
        if len(d.levels) != DRILL_LEVELS:
            _fail(d.id, f"a drill needs exactly {DRILL_LEVELS} levels")
        for level in d.levels:
            claim(level.id)
            _validate_step(level)

    code_steps = {
        s.id for u in course.units for s in [*(s for l in u.lessons for s in l.steps), *u.quiz] if isinstance(s, Code)
    }
    for r in course.rewrites:
        claim(r.id)
        if r.of not in code_steps:
            _fail(r.id, f"rewrites {r.of!r}, which is not a code step in a lesson or quiz")
        if not r.uses and not r.avoids:
            _fail(r.id, "say which style it asks for (uses or avoids)")
        unknown = [s for s in r.uses + r.avoids if s not in STYLES]
        if unknown:
            _fail(r.id, f"unknown style {unknown}")
        _check_runnable(r.id, "starter (it should be a working answer)", r.starter, r.checks, setup=r.setup)
        _validate_step(r.step())

    if course.incidents and course.incidents_unlock_after not in {u.id for u in course.units}:
        _fail("incidents", f"incidents_unlock_after must name a unit, not {course.incidents_unlock_after!r}")
    for ticket in course.incidents:
        claim(ticket.id)
        _validate_lab(ticket)
