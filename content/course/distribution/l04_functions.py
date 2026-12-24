"""Distribution lesson 4: functions. Migrated from CoreWeave-Prep lessons.py lesson 9."""
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, SpotBug, TapFill, Variant

LESSON = Lesson(
    id="dist-l04",
    title="Package your logic in functions",
    minutes=8,
    steps=[
        Explain(
            id="dist-l04-explain",
            body=(
                "<p>Useful scripts are built from small functions: <code>parse_status(text)</code>, <code>needs_attention(rows)</code>. "
                "A function is a named block of code that takes inputs and <b>returns</b> an answer.</p>"
                "<ul><li><code>def name(inputs):</code> starts it, ending in a colon. The body is indented.</li>"
                "<li><code>return value</code> hands the answer back and ends the function.</li>"
                "<li>You call it by name: <code>is_bad(\"errdisabled\")</code>.</li></ul>"
                "<p><b>Return vs print, the big one:</b> <code>print</code> only shows text to a human. The rest of your script can only use what the function "
                "<i>returns</i>. A function that prints the right answer but returns nothing hands back <code>None</code>, and the checks here will fail it.</p>"
            ),
            example=(
                "def is_bad(status):\n"
                '    return status in ["notconnect", "errdisabled"]\n'
                'print(is_bad("connected"))\n'
                'print(is_bad("errdisabled"))\n'
                "def show_only(x):\n"
                '    print("I printed", x)\n'
                "result = show_only(5)\n"
                "print(result)\n"
            ),
        ),
        Predict(
            id="dist-l04-predict",
            prompt="What does this whole program show on screen, from start to finish?",
            note="<p>A function hands a value back only with <code>return</code>. A function without one gives back <code>None</code>. <code>print</code> only shows text on screen. <code>line.split()[1]</code> is the second word.</p>",
            code='def vlan_of(line):\n    print(line.split()[1])\n\nv = vlan_of("Et1 10")\nprint(v)',
            options=["10\nNone", "10\n10", "None"],
            answer=0,
        ),
        TapFill(
            id="dist-l04-tap",
            prompt="Fill the blanks so the function hands back True for errdisabled, and ok ends up as True",
            note=(
                "<ul><li><code>def name(inputs):</code> starts a function. Python has no <code>func</code> keyword.</li>"
                "<li><code>return</code> hands a value back to whoever called the function. <code>print</code> only shows it on screen.</li></ul>"
            ),
            code='{0} is_bad(status):\n    {1} status == "errdisabled"\n\nok = is_bad("errdisabled")',
            tokens=["def", "return", "print", "func", "if"],
            answer=["def", "return"],
        ),
        SpotBug(
            id="dist-l04-bug",
            prompt="n should end up as 1, the number of ports that aren't connected. The function shows 1 on screen, but n ends up as None. Tap the broken line.",
            note="<p><code>print</code> shows a value on screen but hands nothing back. <code>return</code> hands it back to the line that called the function. A function without <code>return</code> gives <code>None</code>.</p>",
            code='def count_bad(statuses):\n    total = 0\n    for s in statuses:\n        if s != "connected":\n            total = total + 1\n    print(total)\n\nn = count_bad(["connected", "notconnect"])',
            bug_line=5,
            fixed_line="    return total",
            explanation="print only shows the number. return hands it back to whoever called the function.",
        ),
        AnotherWay(
            id="dist-l04-another",
            prompt="The same function written in different ways. Which ones give the same name?",
            note=(
                "<ul><li><code>return</code> ends the function straight away, so nothing after it runs.</li>"
                "<li><code>text[8:]</code> is everything from position 8 on, counting from 0. The word <code>Ethernet</code> is 8 letters, at positions 0 to 7.</li>"
                "<li><code>text.replace(\"a\", \"b\")</code> swaps every <code>a</code> for <code>b</code>.</li></ul>"
            ),
            setup='port = "Ethernet12"',
            target="name",
            reference='def short_name(port):\n    if port.startswith("Ethernet"):\n        return "Et" + port[8:]\n    return port\nname = short_name(port)',
            variants=[
                Variant(code='def short_name(port):\n    if port.startswith("Ethernet"):\n        return "Et" + port[8:]\n    else:\n        return port\nname = short_name(port)', same=True,
                        why="The else is optional: after a return nothing else in the function runs, so the last line already acts as the else."),
                Variant(code='def short_name(port):\n    return port.replace("Ethernet", "Et")\nname = short_name(port)', same=True,
                        why=".replace() swaps the text wherever it appears. Short, but it would also change Ethernet in the middle of a string."),
                Variant(code='def short_name(port):\n    return "Et" + port[7:]\nname = short_name(port)', same=False,
                        why="\"Ethernet\" is 8 letters, so slicing from 7 keeps the t: Ett12."),
            ],
            when_to_use="An early return keeps the main path unindented. Reach for .replace() when the text can only appear in one place.",
        ),
        Code(
            id="dist-l04-code",
            prompt=(
                "Finish <code>short_name(port)</code> so it turns <code>\"Ethernet12\"</code> into <code>\"Et12\"</code> and "
                "<code>\"Ethernet1/1\"</code> into <code>\"Et1/1\"</code>, and leaves anything else (like <code>\"Et3\"</code>) unchanged."
            ),
            starter='def short_name(port):\n    # your code here\n    return None\n\n\nprint(short_name("Ethernet12"))\nprint(short_name("Et3"))\n',
            solution='def short_name(port):\n    if port.startswith("Ethernet"):\n        return "Et" + port[8:]\n    return port\n\n\nprint(short_name("Ethernet12"))\nprint(short_name("Et3"))\n',
            checks='check("Ethernet12", short_name("Ethernet12"), "Et12")\ncheck("Ethernet1/1", short_name("Ethernet1/1"), "Et1/1")\ncheck("Et3 unchanged", short_name("Et3"), "Et3")\n',
            hints=[
                'Test the start with if port.startswith("Ethernet"):',
                '"Ethernet" is 8 letters, so port[8:] is everything after it.',
                'return "Et" + port[8:] inside the if, and return port after it.',
            ],
            alternatives=[
                'def short_name(port):\n    return port.replace("Ethernet", "Et")\n\n\nprint(short_name("Ethernet12"))\nprint(short_name("Et3"))\n',
            ],
        ),
    ],
)
