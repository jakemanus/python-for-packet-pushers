"""Core lesson 1: which interface am I under? Migrated from CoreWeave-Prep lessons.py lesson 12."""
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, Reorder, SpotBug, Variant

CONFIG = 'interface Ethernet1\n   description spine1\n!\ninterface Ethernet2\n   shutdown\n!'

LESSON = Lesson(
    id="core-l01",
    title="Configs: which interface am I under?",
    minutes=8,
    steps=[
        Explain(
            id="core-l01-explain",
            body=(
                "<p>A running config isn't a table. A line like <code>   mtu 1500</code> doesn't say which interface it belongs to. "
                "It belongs to the last <code>interface</code> line above it. Your eyes remember \"I'm under Ethernet2 right now\".</p>"
                "<p>Code does the same with a variable that remembers where you are:</p>"
                "<ul><li>Before the loop: <code>current = None</code> (not under any interface yet).</li>"
                "<li>When a line starts with <code>\"interface \"</code>: <code>current = line.split()[1]</code>.</li>"
                "<li>Any other line belongs to <code>current</code>.</li></ul>"
                "<p>Lines under an interface are indented, so use <code>line.strip()</code> before comparing: <code>line.strip() == \"shutdown\"</code>.</p>"
            ),
            example=(
                'config = """interface Ethernet1\n   description spine1\n   mtu 9214\n!\ninterface Ethernet2\n   shutdown\n!"""\n'
                "current = None\n"
                "for line in config.splitlines():\n"
                '    if line.startswith("interface "):\n'
                "        current = line.split()[1]\n"
                '        print("now under", current)\n'
                '    elif line.strip() and line.strip() != "!":\n'
                '        print("   ", current, "has:", line.strip())\n'
            ),
        ),
        Predict(
            id="core-l01-predict",
            prompt="What does this print?",
            code=(
                f"config = {CONFIG!r}\n"
                "current = None\n"
                "for line in config.splitlines():\n"
                '    if line.startswith("interface "):\n'
                "        current = line.split()[1]\n"
                '    elif line.strip() == "shutdown":\n'
                "        print(current)"
            ),
            options=["Ethernet2", "Ethernet1", "None", "shutdown"],
            answer=0,
        ),
        SpotBug(
            id="core-l01-bug",
            prompt="This should find Ethernet2, but it finds nothing. Tap the broken line.",
            code=(
                f"config = {CONFIG!r}\n"
                "shut = []\n"
                "current = None\n"
                "for line in config.splitlines():\n"
                '    if line.startswith("interface "):\n'
                "        current = line.split()[1]\n"
                '    elif line == "shutdown":\n'
                "        shut.append(current)"
            ),
            bug_line=6,
            fixed_line='    elif line.strip() == "shutdown":',
            explanation="The real line is \"   shutdown\" with spaces in front, so it never equals \"shutdown\". Strip it first.",
        ),
        Reorder(
            id="core-l01-reorder",
            prompt="Put the lines in order so it collects each interface's description.",
            setup="config = 'interface Ethernet1\\n   description spine1\\ninterface Ethernet2\\n   description spine2'",
            lines=[
                "desc = {}",
                "current = None",
                "for line in config.splitlines():",
                '    if line.startswith("interface "):',
                "        current = line.split()[1]",
                '    elif line.strip().startswith("description "):',
                "        desc[current] = line.split()[1]",
            ],
        ),
        AnotherWay(
            id="core-l01-another",
            prompt="Two ways to read the interface name. Which ones give the same current?",
            setup='line = "interface Ethernet7"',
            target="current",
            reference="current = line.split()[1]",
            variants=[
                Variant(code='current = line.replace("interface ", "")', same=True,
                        why="Removes the keyword and keeps the rest. Fine while nothing follows the name."),
                Variant(code='current = line[len("interface "):]', same=True,
                        why="Slices off the keyword by its length. Same result, harder to read."),
                Variant(code="current = line.split()[0]", same=False,
                        why="Position 0 is the word interface itself, not the name."),
            ],
            when_to_use="split()[1] is the clearest and ignores extra spaces. Use slicing or replace only when the name itself could contain spaces.",
        ),
        Code(
            id="core-l01-code",
            prompt="Build the list <code>shut</code> of interfaces that have a <code>shutdown</code> line, in order.",
            starter='config = """interface Ethernet1\n   description spine1\n!\ninterface Ethernet2\n   shutdown\n!\ninterface Ethernet3\n   mtu 9214\n!\ninterface Ethernet4\n   shutdown\n!"""\n\nshut = []\ncurrent = None\n# your loop here\n\nprint(shut)\n',
            solution='config = """interface Ethernet1\n   description spine1\n!\ninterface Ethernet2\n   shutdown\n!\ninterface Ethernet3\n   mtu 9214\n!\ninterface Ethernet4\n   shutdown\n!"""\n\nshut = []\ncurrent = None\nfor line in config.splitlines():\n    if line.startswith("interface "):\n        current = line.split()[1]\n    elif line.strip() == "shutdown":\n        shut.append(current)\n\nprint(shut)\n',
            checks='check("shut", shut, ["Ethernet2", "Ethernet4"])\n',
            hints=[
                "Two cases inside the loop: an interface line, and a shutdown line.",
                'if line.startswith("interface "): current = line.split()[1]',
                'elif line.strip() == "shutdown": shut.append(current)',
            ],
        ),
    ],
)
