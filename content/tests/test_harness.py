"""The check harness runs learner code and its checks. The same file runs in Pyodide in the app."""
from pfpp.harness import run


def test_passing_code_passes_every_check():
    result = run('msg = f"{1 + 1} links"', 'check("msg", msg, "2 links")')
    assert result["ok"] is True
    assert result["checks"] == [{"name": "msg", "passed": True, "got": "'2 links'", "expected": "'2 links'"}]
    assert result["error"] is None


def test_failing_check_reports_got_and_expected():
    result = run("vlan = 10", 'check("vlan is a string", vlan, "10")')
    assert result["ok"] is False
    assert result["checks"][0] == {"name": "vlan is a string", "passed": False, "got": "10", "expected": "'10'"}


def test_print_output_is_captured():
    result = run('print("leaf1")', "")
    assert result["stdout"] == "leaf1\n"


def test_exception_in_learner_code_is_reported_with_line():
    result = run("x = 1\ny = parts[3]", 'check("y", y, 1)')
    assert result["ok"] is False
    assert result["error"]["type"] == "NameError"
    assert result["error"]["line"] == 2
    assert "parts" in result["error"]["message"]
    assert result["checks"] == []


def test_no_checks_and_no_error_is_ok():
    assert run("x = 1", "")["ok"] is True


def test_setup_runs_before_learner_code():
    result = run("n = len(text.splitlines())", 'check("lines", n, 2)', setup='text = "a\\nb"')
    assert result["ok"] is True
