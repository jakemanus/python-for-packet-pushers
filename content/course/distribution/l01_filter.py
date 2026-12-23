"""Distribution lesson 1: the core pattern, filtering real output. Migrated from CoreWeave-Prep lessons.py lesson 6."""
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, Reorder, SpotBug, Variant

LESSON = Lesson(
    id="dist-l01",
    title="The core pattern: filter real output",
    minutes=8,
    steps=[
        Explain(
            id="dist-l01-explain",
            body=(
                "<p>This is the heart of most network scripts. Real CLI output has a header line and blank lines you must skip.</p>"
                "<ul><li><code>continue</code> skips the rest of this loop turn and moves to the next line.</li>"
                "<li><code>if not line.strip():</code> is True for a blank line.</li>"
                "<li><b>Unpacking:</b> <code>port, status = line.split()</code> puts two words straight into two variables.</li></ul>"
                "<p>The recipe you'll reuse over and over: 1. empty result list, 2. loop over <code>text.splitlines()</code>, "
                "3. skip blanks and the header, 4. split into fields, 5. if it's interesting, append it.</p>"
            ),
            example=(
                'text = """Port   Status\nEt1    connected\n\nEt2    notconnect"""\n'
                "bad = []\n"
                "for line in text.splitlines():\n"
                '    if not line.strip() or line.startswith("Port"):\n'
                "        continue\n"
                "    port, status = line.split()\n"
                '    if status != "connected":\n'
                "        bad.append(port)\n"
                "print(bad)\n"
            ),
        ),
        Predict(
            id="dist-l01-predict",
            prompt="Without the skip, a blank line reaches the unpacking. What does this print?",
            code='try:\n    port, status = "".split()\n    print("ok")\nexcept ValueError:\n    print("ValueError")',
            options=["ValueError", "ok"],
            answer=0,
        ),
        Reorder(
            id="dist-l01-reorder",
            prompt="Put the recipe in order.",
            lines=[
                "bad = []",
                "for line in text.splitlines():",
                '    if not line.strip() or line.startswith("Port"):',
                "        continue",
                "    port, status = line.split()",
                '    if status != "connected":',
                "        bad.append(port)",
            ],
            setup='text = "Port Status\\nEt1 connected\\n\\nEt2 notconnect"',
        ),
        SpotBug(
            id="dist-l01-bug",
            prompt="This should list the ports that aren't connected. It crashes on the header. Tap the broken line.",
            code='text = "Port Status\\nEt1 connected\\nEt2 notconnect"\nbad = []\nfor line in text.splitlines():\n    if not line.strip():\n        continue\n    port, status = line.split()\n    if status != "connected":\n        bad.append(port)',
            bug_line=3,
            fixed_line='    if not line.strip() or line.startswith("Port"):',
            explanation="Without skipping the header, \"Port Status\" counts as a port that isn't connected.",
        ),
        AnotherWay(
            id="dist-l01-another",
            prompt="The filter as a loop or as a comprehension. Which ones give the same bad list?",
            setup='rows = [("Et1", "connected"), ("Et2", "notconnect"), ("Et3", "errdisabled")]',
            target="bad",
            reference='bad = []\nfor port, status in rows:\n    if status != "connected":\n        bad.append(port)',
            variants=[
                Variant(code='bad = [port for port, status in rows if status != "connected"]', same=True,
                        why="A comprehension with an if at the end keeps only the items that pass the test."),
                Variant(code='bad = [port if status != "connected" else None for port, status in rows]', same=False,
                        why="An if/else in front transforms every item instead of filtering, so you get None for Et1."),
            ],
            when_to_use="Use the comprehension when the filter is one simple test. Keep the loop when you need to skip headers, convert values or print while debugging.",
        ),
        Code(
            id="dist-l01-code",
            prompt=(
                "<code>log</code> holds link events. Build <code>went_down</code>: the interface of every line that says "
                "<code>down</code>, in order. Skip the comment line and the blank line."
            ),
            starter='log = """# log start\n10:01 Et5 down\n10:02 Et5 up\n\n10:03 Et9 down\n10:04 Et2 up"""\n\nwent_down = []\n# your loop here\n\nprint(went_down)\n',
            solution='log = """# log start\n10:01 Et5 down\n10:02 Et5 up\n\n10:03 Et9 down\n10:04 Et2 up"""\n\nwent_down = []\nfor line in log.splitlines():\n    if not line.strip() or line.startswith("#"):\n        continue\n    time, port, event = line.split()\n    if event == "down":\n        went_down.append(port)\n\nprint(went_down)\n',
            checks='check("went_down", went_down, ["Et5", "Et9"])\n',
            hints=[
                "Loop over log.splitlines() and skip lines that are blank or start with #.",
                "Unpack the three words: time, port, event = line.split()",
                'Then: if event == "down": went_down.append(port)',
            ],
        ),
    ],
)
