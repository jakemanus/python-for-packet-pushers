"""Access test-out quiz: pass it to skip the Access lessons."""
from pfpp.schema import Code, Predict, Reorder, SpotBug, TapFill

QUIZ = [
    Predict(
        id="acc-quiz-fstring",
        prompt="What does this print?",
        note="<p>In an f-string (an <code>f</code> before the quotes), each <code>{name}</code> is swapped for that variable's value.</p>",
        code='host = "leaf3"\nvlan = 30\nprint(f"{host} trunk allows {vlan}")',
        options=["leaf3 trunk allows 30", "{host} trunk allows {vlan}", "host trunk allows vlan"],
        answer=0,
    ),
    Predict(
        id="acc-quiz-split",
        prompt="What does this print?",
        note="<p><code>.split()</code> gives a list of the words, ignoring extra spaces. Negative positions count from the end: <code>-1</code> is the last item, <code>-2</code> the one before it.</p>",
        code='parts = "  Et7   server-g   errdisabled   40 ".split()\nprint(parts[-2])',
        options=["errdisabled", "40", "server-g", "Et7"],
        answer=0,
    ),
    TapFill(
        id="acc-quiz-int",
        prompt="a and b are text. Fill the blanks so total is the number 300",
        note="<p>Quotes make a string, even around digits. <code>int()</code> turns text into a number, <code>str()</code> gives text, <code>len()</code> counts characters. <code>+</code> adds numbers.</p>",
        code='a = "120"\nb = "180"\ntotal = {0}(a) {1} int(b)',
        tokens=["int", "str", "+", "-", "len"],
        answer=["int", "+"],
    ),
    Reorder(
        id="acc-quiz-loop",
        prompt="Put the lines in order so it prints ['Et2'].",
        note=(
            "<ul><li><code>\\n</code> is a line break, and <code>.splitlines()</code> gives a list of the lines.</li>"
            "<li><code>port, state = line.split()</code> puts the first word in <code>port</code> and the second in <code>state</code>.</li>"
            "<li>Indented lines belong to the <code>for</code> or <code>if</code> above them.</li></ul>"
        ),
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
        prompt="clean should end up as errdisabled: no outer spaces, all lowercase. Then this would print page. Right now it prints nothing. Tap the line that builds clean wrongly.",
        note="<p><code>==</code> is True only when two strings are identical, capitals included. <code>.strip()</code> removes outer spaces. <code>.lower()</code> makes text lowercase.</p>",
        code='status = "  ErrDisabled "\nclean = status.strip()\nif clean == "errdisabled":\n    print("page")',
        bug_line=1,
        fixed_line="clean = status.strip().lower()",
        explanation="The text is mixed case, so it never equals errdisabled until you lowercase it.",
    ),
    Code(
        id="acc-quiz-code",
        prompt=(
            "Build <code>bad</code>: the port (first word) of every line whose status (last word) is not "
            "<code>connected</code>, in order: <code>[\"Et2\", \"Et4\"]</code>."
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
