"""Regex lesson 1: re.search, the basic building blocks, and what happens when nothing matches."""
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, SpotBug, TapFill, Variant

LESSON = Lesson(
    id="regex-l01",
    title="Find a pattern in a line",
    minutes=8,
    steps=[
        Explain(
            id="regex-l01-explain",
            body=(
                "<p><code>split()</code> is great when the word you want is always in the same place. Log messages move things around. "
                "A <b>regular expression</b> (regex) describes what the text <b>looks like</b> instead of where it sits.</p>"
                "<ul><li><code>\\d</code> is one digit. <code>\\S</code> is one character that isn't a space.</li>"
                "<li><code>+</code> means \"one or more of the thing before it\", so <code>\\d+</code> is a whole number like 65001.</li>"
                "<li>Ordinary letters match themselves: <code>Et\\d+</code> is Et followed by a number.</li></ul>"
                "<p><code>re.search(pattern, text)</code> looks through the text for the first place the pattern fits. "
                "<code>.group()</code> gives you the text it found.</p>"
                "<p>Write patterns as <code>r\"...\"</code>. The <code>r</code> tells Python to leave the backslashes alone.</p>"
            ),
            example=(
                "import re\n\n"
                'line = "Interface Et12 changed state to down"\n'
                'm = re.search(r"Et\\d+", line)\n'
                "print(m.group())\n"
            ),
        ),
        Predict(
            id="regex-l01-predict",
            prompt="What does this print?",
            note=(
                "<ul><li><code>re.search(pattern, text)</code> finds the first place the pattern fits, or gives <code>None</code>.</li>"
                "<li><code>\\d+</code> is one or more digits.</li>"
                "<li><code>m.group()</code> is the whole text that matched.</li></ul>"
            ),
            code='import re\nline = "vlan 120 has 48 ports"\nm = re.search(r"\\d+", line)\nprint(m.group())',
            options=["120", "1", "48", "12048"],
            answer=0,
        ),
        TapFill(
            id="regex-l01-tap",
            prompt="The line has an AS number after the letters AS. Fill the blanks so this prints AS65001.",
            note=(
                "<ul><li><code>re.search(pattern, text)</code> finds the first place the pattern fits, or gives <code>None</code>.</li>"
                "<li><code>\\d+</code> is one or more digits. <code>\\S</code> is exactly one character that isn't a space.</li>"
                "<li><code>m.group()</code> is the whole text that matched.</li>"
                "<li><code>.split()</code> and <code>.strip()</code> work on text, not on a match.</li></ul>"
            ),
            code='import re\nline = "peer 10.0.0.1 AS65001 is up"\nm = re.{0}(r"AS{1}", line)\nprint(m.{2}())',
            tokens=["search", "split", "\\d+", "\\S", "group", "strip"],
            answer=["search", "\\d+", "group"],
        ),
        Explain(
            id="regex-l01-explain-none",
            body=(
                "<p>When the pattern isn't in the text, <code>re.search</code> returns <code>None</code>. "
                "<code>None</code> has no <code>.group()</code>, so calling it crashes with <code>AttributeError</code>.</p>"
                "<p>Check first with <code>if m:</code>. A match counts as true, and <code>None</code> counts as false.</p>"
            ),
            example=(
                "import re\n\n"
                'for line in ["Et1 is down", "fan 2 failed"]:\n'
                '    m = re.search(r"Et\\d+", line)\n'
                "    if m:\n"
                '        print("found", m.group())\n'
                "    else:\n"
                '        print("no port in:", line)\n'
            ),
        ),
        SpotBug(
            id="regex-l01-bug",
            prompt=(
                "This should print Et1 and quietly skip the fan line, which has no port in it. Instead it crashes with "
                "AttributeError: 'NoneType' object has no attribute 'group'. Tap the broken line."
            ),
            note=(
                "<ul><li><code>re.search(pattern, text)</code> finds the first place the pattern fits, or gives <code>None</code>.</li>"
                "<li><code>if x:</code> is false when x is <code>None</code> or empty text, and true for a match or any other text.</li>"
                "<li><code>m.group()</code> is the whole text that matched.</li></ul>"
            ),
            code='import re\nfor line in ["Et1 is down", "fan 2 failed"]:\n    m = re.search(r"Et\\d+", line)\n    if line:\n        print(m.group())',
            bug_line=3,
            fixed_line="    if m:",
            explanation="It checks that the line has text, but it needs to check that a match was found. On the fan line m is None.",
        ),
        AnotherWay(
            id="regex-l01-another",
            prompt="Different ways to pull the port out of this line. Which ones give the same port?",
            note=(
                "<ul><li><code>\\d</code> is exactly one digit. <code>\\d+</code> is one or more digits. <code>\\S+</code> is one or more characters that aren't spaces.</li>"
                "<li><code>re.search(...).group()</code> is the text that matched.</li>"
                "<li><code>.split()</code> makes a list of the words, and <code>[1]</code> is the second one.</li></ul>"
            ),
            setup='import re\nline = "Interface Et12 changed state to down"',
            target="port",
            reference='port = re.search(r"Et\\d+", line).group()',
            variants=[
                Variant(code="port = line.split()[1]", same=True,
                        why="The port is the second word, and counting starts at 0, so [1] finds it."),
                Variant(code='port = re.search(r"Et\\d", line).group()', same=False,
                        why="Without the +, \\d is exactly one digit, so you get Et1 instead of Et12."),
                Variant(code='port = re.search(r"Et\\S+", line).group()', same=True,
                        why="\\S+ takes everything up to the next space, which is 12 here."),
            ],
            when_to_use="If the word is always in the same column, split() is simpler. Use a regex when its position changes from line to line.",
        ),
        Code(
            id="regex-l01-code",
            prompt=(
                "Each line of <code>log</code> may mention one port, written as <code>Et</code> and a number, but never in the same position. "
                "Build <code>ports</code>: the port from every line that has one, in order. Skip lines with no port."
            ),
            note=(
                "<ul><li><code>re.search(pattern, text)</code> finds the first place the pattern fits, or gives <code>None</code>.</li>"
                "<li><code>\\d+</code> is one or more digits.</li>"
                "<li><code>m.group()</code> is the whole text that matched.</li>"
                "<li><code>if m:</code> is true when there was a match, and false for <code>None</code>.</li></ul>"
            ),
            starter='import re\n\nlog = """Interface Et12 changed state to down\nfan 2 failed\nLLDP: new neighbor on Et3\npower supply 1 ok\nerrors rising on port Et48 since 10:02"""\n\nports = []\n# your loop here\n\nprint(ports)\n',
            solution='import re\n\nlog = """Interface Et12 changed state to down\nfan 2 failed\nLLDP: new neighbor on Et3\npower supply 1 ok\nerrors rising on port Et48 since 10:02"""\n\nports = []\nfor line in log.splitlines():\n    m = re.search(r"Et\\d+", line)\n    if m:\n        ports.append(m.group())\n\nprint(ports)\n',
            checks='check("ports", ports, ["Et12", "Et3", "Et48"])\n',
            hints=[
                "Loop over log.splitlines() and search each line for Et followed by a number.",
                'The search is: m = re.search(r"Et\\d+", line)',
                "Lines with no port give None, so: if m: ports.append(m.group())",
            ],
        ),
    ],
)
