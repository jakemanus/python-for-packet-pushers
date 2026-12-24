"""Core lesson 2: check a config against requirements. Migrated from CoreWeave-Prep lessons.py lesson 13."""
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, TapFill, Variant

LESSON = Lesson(
    id="core-l02",
    title="Check a config against requirements",
    minutes=7,
    steps=[
        Explain(
            id="core-l02-explain",
            body=(
                "<p>Does this switch have every setting your standard requires? That's a config compliance check. The trick is to "
                "<b>loop over the requirements, not the lines</b>. For each requirement, ask \"is it there?\" and collect the ones that aren't.</p>"
                "<ul><li><code>\"ntp server\" in config</code> is True if that text appears anywhere in the config.</li>"
                "<li><code>not in</code> is the opposite: <code>if req not in config:</code></li></ul>"
                "<p><b>Simple first, then improve.</b> <code>in</code> on the whole config also matches a comment like "
                "<code>! ntp server old</code>. The stricter version checks that some line actually <i>starts</i> with the requirement. "
                "If you ship the simple version, leave a comment noting that limit.</p>"
            ),
            example=(
                'config = """hostname leaf1\nntp server 10.0.0.50\n! logging host was removed"""\n'
                'required = ["ntp server", "logging host"]\n'
                "for req in required:\n"
                '    print(req, "->", req in config)\n'
                "lines = [l.strip() for l in config.splitlines()]\n"
                "for req in required:\n"
                '    print(req, "really set ->", any(l.startswith(req) for l in lines))\n'
            ),
        ),
        Predict(
            id="core-l02-predict",
            prompt="What does this print?",
            note="<p><code>\"text\" in config</code> is True when that text appears <b>anywhere</b> in the string. It doesn't know what a comment is. <code>\\n</code> is a line break.</p>",
            code='config = "hostname leaf1\\n! logging host 10.0.0.9 removed"\nprint("logging host" in config)',
            options=["True", "False"],
            answer=0,
        ),
        TapFill(
            id="core-l02-tap",
            prompt="Fill the blanks so missing ends up as ['snmp-server'], the setting that isn't in the config",
            note=(
                "<ul><li><code>a in b</code> is True when text <code>a</code> appears inside <code>b</code>. <code>not in</code> is the opposite.</li>"
                "<li>Lists have <code>.append(x)</code> to add an item. They have no <code>.add()</code>.</li></ul>"
            ),
            code='config = "ntp server 10.0.0.50"\nmissing = []\nfor req in ["ntp server", "snmp-server"]:\n    if req {0} config:\n        missing.{1}(req)',
            tokens=["not in", "in", "append", "add", "=="],
            answer=["not in", "append"],
        ),
        AnotherWay(
            id="core-l02-another",
            prompt="Different ways to find the missing settings. Which ones end up with the same missing list for this config?",
            note=(
                "<ul><li><code>\\n</code> is a line break, so <code>config</code> has two lines.</li>"
                "<li><code>[x for x in items if test]</code> keeps the items that pass the test.</li>"
                "<li><code>any(test for l in lines)</code> is True when at least one line passes. <code>not any(...)</code> means none did.</li>"
                "<li><code>l.startswith(req)</code> is True when the line begins with that text.</li></ul>"
            ),
            setup='config = "hostname leaf2\\nntp server 10.0.0.50"\nrequired = ["ntp server", "logging host", "snmp-server"]',
            target="missing",
            reference="missing = []\nfor req in required:\n    if req not in config:\n        missing.append(req)",
            variants=[
                Variant(code="missing = [req for req in required if req not in config]", same=True,
                        why="The same filter as a comprehension."),
                Variant(code="missing = [req for req in required if not any(l.startswith(req) for l in config.splitlines())]", same=True,
                        why="The stricter version: only a line that starts with the setting counts. Same answer here, safer with comments."),
                Variant(code="missing = [line for line in config.splitlines() if line not in required]", same=False,
                        why="This loops over the config lines instead of the requirements, so it answers a different question."),
            ],
            when_to_use="Loop over what's required. Start with the simple in check, then tighten it to the startswith version.",
        ),
        Code(
            id="core-l02-code",
            prompt="Make <code>missing</code> the list of settings from <code>required</code> whose text doesn't appear in <code>config</code>, in the same order as <code>required</code>.",
            starter='config = """hostname leaf2\nntp server 10.0.0.50\nspanning-tree mode mstp\n"""\nrequired = ["ntp server", "logging host", "spanning-tree mode", "snmp-server"]\n\nmissing = []\n# loop over required here\n\nprint(missing)\n',
            solution='config = """hostname leaf2\nntp server 10.0.0.50\nspanning-tree mode mstp\n"""\nrequired = ["ntp server", "logging host", "spanning-tree mode", "snmp-server"]\n\nmissing = []\nfor req in required:\n    if req not in config:\n        missing.append(req)\n\nprint(missing)\n',
            checks='check("missing", missing, ["logging host", "snmp-server"])\n',
            hints=[
                "Loop over required, not over the config lines.",
                "if req not in config:",
                "Then missing.append(req).",
            ],
            alternatives=[
                'config = """hostname leaf2\nntp server 10.0.0.50\nspanning-tree mode mstp\n"""\nrequired = ["ntp server", "logging host", "spanning-tree mode", "snmp-server"]\n\nmissing = [req for req in required if req not in config]\n\nprint(missing)\n',
            ],
        ),
    ],
)
