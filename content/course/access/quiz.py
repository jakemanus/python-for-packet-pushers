"""Access test-out quiz: pass it to skip the Access lessons."""
from pfpp.schema import Code, Predict, Reorder, SpotBug, TapFill

QUIZ = [
    Predict(
        id="acc-quiz-fstring",
        prompt="What does this print?",
        code='host = "leaf3"\nvlan = 30\nprint(f"{host} trunk allows {vlan}")',
        options=["leaf3 trunk allows 30", "{host} trunk allows {vlan}", "host trunk allows vlan"],
        answer=0,
    ),
    Predict(
        id="acc-quiz-split",
        prompt="What does this print?",
        code='parts = "  Et7   server-g   errdisabled   40 ".split()\nprint(parts[-2])',
        options=["errdisabled", "40", "server-g", "Et7"],
        answer=0,
    ),
    TapFill(
        id="acc-quiz-int",
        prompt="Fill the blanks so total is the number 300",
        code='a = "120"\nb = "180"\ntotal = {0}(a) {1} int(b)',
        tokens=["int", "str", "+", "-", "len"],
        answer=["int", "+"],
    ),
    Reorder(
        id="acc-quiz-loop",
        prompt="Put the lines in order so it prints ['Et2'].",
        lines=[
            "down = []",
            'for line in "Et1 up\\nEt2 down".splitlines():',
            "    port, state = line.split()",
            '    if state == "down":',
            "        down.append(port)",
            "print(down)",
        ],
    ),
    SpotBug(
        id="acc-quiz-bug",
        prompt="This should print page for errdisabled. Tap the broken line.",
        code='status = "  ErrDisabled "\nclean = status.strip()\nif clean == "errdisabled":\n    print("page")',
        bug_line=1,
        fixed_line="clean = status.strip().lower()",
        explanation="The text is mixed case, so it never equals errdisabled until you lowercase it.",
    ),
    Code(
        id="acc-quiz-code",
        prompt=(
            "Build <code>bad</code>: the port (first word) of every line whose status (last word) is not "
            "<code>connected</code>, in order."
        ),
        starter='text = """Et1 server-a connected\nEt2 server-b notconnect\nEt3 uplink connected\nEt4 server-c errdisabled"""\n\nbad = []\n# your loop here\n\nprint(bad)\n',
        solution='text = """Et1 server-a connected\nEt2 server-b notconnect\nEt3 uplink connected\nEt4 server-c errdisabled"""\n\nbad = []\nfor line in text.splitlines():\n    parts = line.split()\n    if parts[-1] != "connected":\n        bad.append(parts[0])\n\nprint(bad)\n',
        checks='check("bad", bad, ["Et2", "Et4"])\n',
        hints=[
            "Loop over text.splitlines() and split each line.",
            "The status is parts[-1]; the port is parts[0].",
            'if parts[-1] != "connected": bad.append(parts[0])',
        ],
    ),
]
