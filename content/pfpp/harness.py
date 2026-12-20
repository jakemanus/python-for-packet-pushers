"""Run learner code, then its checks, and report what happened.

This file has no imports outside the standard library so the app can load
the very same source into Pyodide. Keep it that way.
"""
import contextlib
import io
import sys
import traceback

LEARNER_FILE = "<your code>"


def _describe_error(exc):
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
        "traceback": "".join(traceback.format_exception_only(type(exc), exc)).strip(),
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
            error = _describe_error(exc)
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
