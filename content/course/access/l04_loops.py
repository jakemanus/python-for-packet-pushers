"""Lesson 4: loops over every line. Migrated from CoreWeave-Prep lessons.py lesson 4."""
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, Reorder, SpotBug, Variant

LESSON = Lesson(
    id="acc-l04",
    title="Do it for every line",
    minutes=7,
    steps=[
        Explain(
            id="acc-l04-explain",
            body=(
                "<p>A <code>for</code> loop runs the same lines once per item: \"for each port in ports, do this\".</p>"
                "<p><b>Indentation matters.</b> The loop's lines are pushed in by 4 spaces, and the <code>for</code> line ends with a colon. "
                "The first line that isn't indented runs after the loop.</p>"
                "<p>Multi-line text goes in triple quotes. <code>text.splitlines()</code> turns it into a list of lines, so you can loop over any CLI output.</p>"
                "<p>The most-used pattern: start an empty list, loop, <code>append</code> what you want, use the list after the loop.</p>"
            ),
            example=(
                'text = """Et1 connected\nEt2 notconnect\nEt3 connected"""\n'
                "names = []\n"
                "for line in text.splitlines():\n"
                "    names.append(line.split()[0])\n"
                "print(names)\n"
            ),
        ),
        Predict(
            id="acc-l04-predict",
            prompt="What does this print?",
            note="<p>A <code>for</code> loop runs its indented lines once for every item in the list. The first line that isn't indented runs once, after the loop.</p>",
            code='count = 0\nfor p in ["Et1", "Et2", "Et3"]:\n    count = count + 1\nprint(count)',
            options=["3", "1", "0"],
            answer=0,
        ),
        Reorder(
            id="acc-l04-reorder",
            prompt="Put the lines in order so it prints [10, 20].",
            note=(
                "<ul><li><code>\\n</code> inside quotes is a line break, and <code>.splitlines()</code> gives a list of the lines.</li>"
                "<li>An indented line belongs to the <code>for</code> above it.</li>"
                "<li><code>line.split()[1]</code> is the second word, and <code>int()</code> makes it a number.</li></ul>"
            ),
            lines=["vlans = []", 'for line in "Et1 10\\nEt2 20".splitlines():', "    vlans.append(int(line.split()[1]))", "print(vlans)"],
        ),
        SpotBug(
            id="acc-l04-bug",
            prompt="This should print ['Et1', 'Et2', 'Et3'], but it prints only Et3. Tap the broken line.",
            note=(
                "<ul><li><code>\\n</code> inside quotes is a line break, so <code>text</code> has three lines.</li>"
                "<li><code>line.split()[0]</code> is the first word of the line.</li>"
                "<li><code>x = value</code> replaces whatever was in <code>x</code>. <code>x.append(value)</code> adds to a list.</li></ul>"
            ),
            code='text = "Et1 up\\nEt2 up\\nEt3 down"\nnames = []\nfor line in text.splitlines():\n    names = line.split()[0]\nprint(names)',
            bug_line=3,
            fixed_line="    names.append(line.split()[0])",
            explanation="names = ... replaces the list with one name on every turn, so only the last one survives. append adds to the list instead.",
        ),
        AnotherWay(
            id="acc-l04-another",
            prompt="Different ways to build a list. Which ones end up with the same vlans?",
            note=(
                "<ul><li><code>\\n</code> is a line break, so <code>text</code> has three lines.</li>"
                "<li><code>[f(x) for x in items]</code> is a list comprehension: it does <code>f(x)</code> for every item and collects the answers in a list.</li>"
                "<li><code>range(len(lines))</code> counts through the positions: 0, 1, 2.</li>"
                "<li><code>for i, line in enumerate(lines)</code> gives two things each turn: the position in <code>i</code> (0, 1, 2) and the item in <code>line</code>.</li></ul>"
            ),
            setup='text = "Et1 10\\nEt2 20\\nEt3 10"',
            target="vlans",
            reference="vlans = []\nfor line in text.splitlines():\n    vlans.append(int(line.split()[1]))",
            variants=[
                Variant(code="vlans = [int(line.split()[1]) for line in text.splitlines()]", same=True,
                        why="A list comprehension: the loop and the append squeezed into one line."),
                Variant(code="lines = text.splitlines()\nvlans = []\nfor i in range(len(lines)):\n    vlans.append(int(lines[i].split()[1]))",
                        same=True, why="Looping over positions with range(len(...)) works, but you have to index the list yourself."),
                Variant(code="vlans = []\nfor i, line in enumerate(text.splitlines()):\n    vlans.append(i)", same=False,
                        why="enumerate gives you the position AND the item. This appends the position (0, 1, 2), not the VLAN."),
            ],
            when_to_use="Start with the plain loop. Reach for a comprehension once the loop is a single append. Use enumerate, not range(len()), when you need the position too.",
        ),
        Code(
            id="acc-l04-code",
            prompt="Build the list <code>vlans</code> holding the VLAN (second word) of each line, <b>as numbers</b>, in order: <code>[10, 20, 10, 30]</code>. Use a loop and <code>append</code>.",
            starter='text = """Et1 10\nEt2 20\nEt3 10\nEt4 30"""\n\nvlans = []\n# loop over the lines here\n\nprint(vlans)\n',
            solution='text = """Et1 10\nEt2 20\nEt3 10\nEt4 30"""\n\nvlans = []\nfor line in text.splitlines():\n    parts = line.split()\n    vlans.append(int(parts[1]))\n\nprint(vlans)\n',
            checks='check("vlans", vlans, [10, 20, 10, 30])\n',
            hints=[
                "Loop with: for line in text.splitlines():",
                "Inside the loop, split the line: parts = line.split()",
                "Then append the number: vlans.append(int(parts[1])). Indent both lines.",
            ],
            alternatives=[
                'text = """Et1 10\nEt2 20\nEt3 10\nEt4 30"""\n\nvlans = [int(line.split()[1]) for line in text.splitlines()]\n\nprint(vlans)\n',
            ],
        ),
    ],
)
