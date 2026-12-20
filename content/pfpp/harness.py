"""Run learner code, then its checks, and report what happened.

This file has no imports outside the standard library so the app can load
the very same source into Pyodide. Keep it that way.
"""
import contextlib
import io
import sys
import traceback

LEARNER_FILE = "<your code>"


def _traceback(exc, sources):
    """A normal Python traceback, minus this harness's own frames."""
    frames = [f for f in traceback.extract_tb(exc.__traceback__) if f.filename in sources]
    out = []
    if frames:
        out.append("Traceback (most recent call last):")
        for f in frames:
            out.append(f'  File "{f.filename}", line {f.lineno}, in {f.name}')
            lines = sources[f.filename].splitlines()
            if f.lineno and 0 < f.lineno <= len(lines):
                out.append("    " + lines[f.lineno - 1].strip())
    out.append("".join(traceback.format_exception_only(type(exc), exc)).rstrip())
    return "\n".join(out)


def _describe_error(exc, sources):
    line = None
    for frame in traceback.extract_tb(exc.__traceback__):
        if frame.filename == LEARNER_FILE:
            line = frame.lineno
    if isinstance(exc, SyntaxError) and exc.filename == LEARNER_FILE:
        line = exc.lineno
    return {
        "type": type(exc).__name__,
        "message": str(exc),
        "line": line,
        "traceback": _traceback(exc, sources),
    }


def run(code, checks, setup=""):
    """Execute setup, then code, then checks. Never raises.

    Returns {"ok", "stdout", "error", "checks": [{"name", "passed", "got", "expected"}]}.
    """
    results = []

    def check(name, got, expected):
        results.append({"name": name, "passed": got == expected, "got": repr(got), "expected": repr(expected)})

    namespace = {"__name__": "__learner__", "check": check}
    out = io.StringIO()
    error = None
    with contextlib.redirect_stdout(out):
        try:
            if setup:
                exec(compile(setup, "<setup>", "exec"), namespace)
            exec(compile(code, LEARNER_FILE, "exec"), namespace)
            if checks:
                exec(compile(checks, "<checks>", "exec"), namespace)
        except BaseException as exc:  # learner code can raise anything, including SystemExit
            if isinstance(exc, KeyboardInterrupt):
                raise
            error = _describe_error(exc, {"<setup>": setup, LEARNER_FILE: code, "<checks>": checks})
            if _came_from_learner(exc):
                results = []  # checks never ran against working code
    ok = error is None and all(r["passed"] for r in results)
    return {"ok": ok, "stdout": out.getvalue(), "error": error, "checks": results}


def _came_from_learner(exc):
    if isinstance(exc, SyntaxError):
        return exc.filename == LEARNER_FILE
    return any(f.filename == LEARNER_FILE for f in traceback.extract_tb(exc.__traceback__))


if __name__ == "__main__":  # tiny manual smoke test
    print(run(sys.argv[1] if len(sys.argv) > 1 else "x = 1", ""))
