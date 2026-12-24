"""Regex lesson 5: a whole log. Compiled patterns, rows from named groups, and re.sub to mask secrets."""
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, Reorder, SpotBug, TapFill, Variant

LESSON = Lesson(
    id="regex-l05",
    title="Turn a log into rows, and mask secrets",
    minutes=10,
    steps=[
        Explain(
            id="regex-l05-explain",
            body=(
                "<p>The recipe for a log file is the one you know: loop over the lines, skip what doesn't fit, build a list. "
                "The regex replaces the split.</p>"
                "<ul><li><code>re.compile(pattern)</code> saves a pattern in a variable, so it has a name and sits at the top of the script. "
                "Then call <code>LINK.search(line)</code> with just the text.</li>"
                "<li>With named groups, <code>m.groupdict()</code> is a ready-made row.</li></ul>"
            ),
            example=(
                "import re\n\n"
                'LINK = re.compile(r"Interface (?P<port>\\S+), changed state to (?P<state>up|down)")\n\n'
                'log = """10:01 leaf1 Interface Et5, changed state to down\n10:02 leaf1 fan 2 failed\n10:03 leaf1 Interface Et5, changed state to up"""\n'
                "rows = []\n"
                "for line in log.splitlines():\n"
                "    m = LINK.search(line)\n"
                "    if m:\n"
                "        rows.append(m.groupdict())\n"
                "for row in rows:\n"
                "    print(row)\n"
            ),
        ),
        Predict(
            id="regex-l05-predict",
            prompt="What does this print?",
            note=(
                "<ul><li><code>re.compile(pattern)</code> saves a pattern, and <code>PEER.search(text)</code> uses it.</li>"
                "<li><code>(?P&lt;ip&gt;\\S+)</code> matches a run of characters that aren't spaces and names it <code>ip</code>.</li>"
                "<li><code>m.groupdict()</code> gives a dict of each group's name and the text it matched.</li></ul>"
            ),
            code='import re\nPEER = re.compile(r"peer (?P<ip>\\S+) (?P<state>\\S+)")\nm = PEER.search("10:04 peer 10.0.0.1 Idle")\nprint(m.groupdict())',
            options=[
                "{'ip': '10.0.0.1', 'state': 'Idle'}",
                "{'ip': '10:04', 'state': 'peer'}",
                "('10.0.0.1', 'Idle')",
                "peer 10.0.0.1 Idle",
            ],
            answer=0,
        ),
        Reorder(
            id="regex-l05-reorder",
            prompt="Put the lines in order so this prints ['Et5', 'Et9'], the ports that went down.",
            note=(
                "<ul><li><code>re.compile(pattern)</code> saves a pattern, and <code>DOWN.search(line)</code> uses it. It gives <code>None</code> when nothing fits.</li>"
                "<li><code>if m:</code> is true when there was a match, and false for <code>None</code>.</li>"
                "<li><code>m.group(1)</code> is what the parentheses matched.</li></ul>"
            ),
            lines=[
                "import re",
                'DOWN = re.compile(r"(\\S+) went down")',
                "ports = []",
                'for line in ["Et5 went down", "Et5 came up", "Et9 went down"]:',
                "    m = DOWN.search(line)",
                "    if m:",
                "        ports.append(m.group(1))",
                "print(ports)",
            ],
        ),
        Explain(
            id="regex-l05-explain-sub",
            body=(
                "<p><code>re.sub(pattern, replacement, text)</code> replaces every match. It's the tool for hiding passwords before you paste "
                "a config into a ticket.</p>"
                "<p>In the replacement, <code>\\1</code> puts back whatever the first parentheses caught, so you can keep the "
                "start of the line and change only the end.</p>"
            ),
            example=(
                "import re\n\n"
                'line = "snmp-server community s3cret ro"\n'
                'print(re.sub(r"community \\S+", "community HIDDEN", line))\n'
                'print(re.sub(r"(community) \\S+", r"\\1 HIDDEN", line))\n'
            ),
        ),
        TapFill(
            id="regex-l05-tap",
            prompt="Fill the blanks so this prints: username admin secret HIDDEN",
            note=(
                "<ul><li><code>re.sub(pattern, new, text)</code> gives a copy of the text with every match replaced by <code>new</code>.</li>"
                "<li><code>re.search</code> only finds a match, and <code>re.findall</code> makes a list of matches.</li>"
                "<li><code>\\1</code> in the replacement puts back what the first parentheses matched, and <code>\\2</code> the second.</li></ul>"
            ),
            code='import re\nline = "username admin secret abc123"\nprint(re.{0}(r"(secret) \\S+", r"{1} HIDDEN", line))',
            tokens=["sub", "search", "findall", "\\1", "\\2"],
            answer=["sub", "\\1"],
        ),
        SpotBug(
            id="regex-l05-bug",
            prompt=(
                "This should print the line with the key hidden: key HIDDEN. It still prints key abc123. "
                "Tap the broken line."
            ),
            note=(
                "<ul><li><code>re.sub(pattern, new, text)</code> gives a copy of the text with every match replaced by <code>new</code>.</li>"
                "<li>Text in Python never changes in place. A changed copy is lost unless you save it in a variable.</li>"
                "<li><code>\\S+</code> is one or more characters that aren't spaces.</li></ul>"
            ),
            code='import re\nline = "key abc123"\nre.sub(r"key \\S+", "key HIDDEN", line)\nprint(line)',
            bug_line=2,
            fixed_line='line = re.sub(r"key \\S+", "key HIDDEN", line)',
            explanation="The new text was thrown away. Save what re.sub returns.",
        ),
        AnotherWay(
            id="regex-l05-another",
            prompt="Different ways to hide the key in this line. Which ones give the same safe text?",
            note=(
                "<ul><li><code>re.sub(pattern, new, text)</code> gives a copy of the text with every match replaced by <code>new</code>.</li>"
                "<li><code>\\1</code> in the replacement puts back what the first parentheses matched.</li>"
                "<li><code>\\S+</code> is one or more characters that aren't spaces.</li>"
                "<li><code>.replace(old, new)</code> swaps one exact piece of text for another.</li></ul>"
            ),
            setup='import re\nline = "key abc123"',
            target="safe",
            reference='safe = re.sub(r"key \\S+", "key HIDDEN", line)',
            variants=[
                Variant(code='safe = re.sub(r"(key) \\S+", r"\\1 HIDDEN", line)', same=True,
                        why="\\1 puts the word key back, so the result is identical."),
                Variant(code='safe = line.replace("abc123", "HIDDEN")', same=True,
                        why="Works here, but only because you already know the exact key."),
                Variant(code='safe = re.sub(r"\\S+", "HIDDEN", line)', same=False,
                        why="\\S+ fits every word, so you get HIDDEN HIDDEN."),
            ],
            when_to_use="Use replace() for fixed text you know in advance. Use re.sub when you only know what the secret looks like.",
        ),
        Code(
            id="regex-l05-code",
            prompt=(
                "Build <code>rows</code> from the BGP lines of <code>log</code>: one dict per line with keys <code>time</code>, <code>ip</code> and "
                "<code>state</code>, all text. <code>time</code> is the first word, <code>ip</code> is the word after <code>neighbor</code> and "
                "<code>state</code> is the last word. Skip lines that aren't about a neighbor. The first row should be "
                "<code>{\"time\": \"10:01\", \"ip\": \"10.0.0.1\", \"state\": \"Idle\"}</code>."
            ),
            note=(
                "<ul><li><code>(?P&lt;ip&gt;...)</code> is a pair of parentheses with a name, here <code>ip</code>.</li>"
                "<li><code>\\S+</code> is a run of characters that aren't spaces. <code>.*</code> is any text at all, including none.</li>"
                "<li><code>m.groupdict()</code> gives a dict of each group's name and the text it matched.</li>"
                "<li><code>if m:</code> is true when there was a match, and false for <code>None</code>.</li></ul>"
            ),
            starter='import re\n\nlog = """10:01 leaf1 BGP: neighbor 10.0.0.1 changed to Idle\n10:02 leaf1 fan 2 failed\n10:05 leaf2 BGP: neighbor 10.0.0.9 changed to Active\n10:07 leaf1 BGP: neighbor 10.0.0.1 changed to Established"""\n\nrows = []\n# your code here\n\nfor row in rows:\n    print(row)\n',
            solution='import re\n\nlog = """10:01 leaf1 BGP: neighbor 10.0.0.1 changed to Idle\n10:02 leaf1 fan 2 failed\n10:05 leaf2 BGP: neighbor 10.0.0.9 changed to Active\n10:07 leaf1 BGP: neighbor 10.0.0.1 changed to Established"""\n\nBGP = re.compile(r"^(?P<time>\\S+) .*neighbor (?P<ip>\\S+) changed to (?P<state>\\S+)$")\n\nrows = []\nfor line in log.splitlines():\n    m = BGP.search(line)\n    if m:\n        rows.append(m.groupdict())\n\nfor row in rows:\n    print(row)\n',
            checks=(
                'check("number of rows", len(rows), 3)\n'
                'check("rows", rows, [{"time": "10:01", "ip": "10.0.0.1", "state": "Idle"}, '
                '{"time": "10:05", "ip": "10.0.0.9", "state": "Active"}, '
                '{"time": "10:07", "ip": "10.0.0.1", "state": "Established"}])\n'
            ),
            hints=[
                "Name three groups: time at the start, ip after neighbor, state after changed to. Between the time and neighbor, .* matches any text.",
                'BGP = re.compile(r"(?P<time>\\S+) .*neighbor (?P<ip>\\S+) changed to (?P<state>\\S+)")',
                "Loop over log.splitlines(): m = BGP.search(line), then if m: rows.append(m.groupdict())",
            ],
        ),
    ],
)
