"""Validate the course and export it as the JSON the app loads.

    python -m pfpp.build            write ../public/course.json
    python -m pfpp.build --check    fail if ../public/course.json is out of date
"""
from __future__ import annotations

import dataclasses
import json
import sys
from pathlib import Path

from pfpp import harness
from pfpp.harness import run
from pfpp.schema import SIMULATED, AnotherWay, Course, Explain, validate, value_of

HERE = Path(__file__).resolve().parent
OUT = HERE.parent.parent / "public" / "course.json"
GIVEN_LABEL = "Already set for you"


def _step_dict(step):
    d = dataclasses.asdict(step)
    if isinstance(step, Explain) and step.example:
        d["example_output"] = run(step.example, "")["stdout"]
    if not isinstance(step, Explain):
        # Whatever the hidden setup provides is always shown, so no question relies on something unseen.
        d["given"] = step.given or ({GIVEN_LABEL: step.setup} if step.setup else {})
    if isinstance(step, AnotherWay):
        d["result"] = f"{step.target} = {value_of(step.setup, step.reference, step.target)[1]!r}"
    return d


def export(course: Course) -> str:
    data = {
        "version": course.version,
        # the check runner plus the simulated libraries it makes importable
        "harness": Path(harness.__file__).read_text(encoding="utf-8") + f"\n\nsimulate({SIMULATED!r})\n",
        "units": [
            {
                "id": u.id,
                "title": u.title,
                "host": u.host,
                "lessons": [
                    {"id": l.id, "title": l.title, "minutes": l.minutes, "steps": [_step_dict(s) for s in l.steps]}
                    for l in u.lessons
                ],
                "labs": [dataclasses.asdict(lab) for lab in u.labs],
                "quiz": [_step_dict(s) for s in u.quiz],
            }
            for u in course.units
        ],
        "drills": [{"id": d.id, "title": d.title, "levels": [_step_dict(s) for s in d.levels]} for d in course.drills],
        "drills_unlock_after": course.drills_unlock_after,
        "rewrites": [{**_step_dict(r.step()), "of": r.of, "when_to_use": r.when_to_use} for r in course.rewrites],
        "incidents": [dataclasses.asdict(ticket) for ticket in course.incidents],
        "incidents_unlock_after": course.incidents_unlock_after,
    }
    return json.dumps(data, indent=1, ensure_ascii=False) + "\n"


def main(argv: list[str]) -> int:
    from course import COURSE

    validate(COURSE)
    text = export(COURSE)
    if "--check" in argv:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            print(f"{OUT} is out of date: run `npm run content`", file=sys.stderr)
            return 1
        print("course.json is up to date")
        return 0
    OUT.write_text(text, encoding="utf-8", newline="\n")
    lessons = sum(len(u.lessons) for u in COURSE.units)
    print(f"wrote {OUT.name}: {len(COURSE.units)} units, {lessons} lessons")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
