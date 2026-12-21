"""Core lesson 3: bad input. Migrated from CoreWeave-Prep lessons.py lesson 14."""
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, Reorder, TapFill, Variant

STARTER = '''text = """Et1 100
Et2 400
Et3 fast
Et4
Et5 100"""

total = 0
bad = []
# your loop here

print(total, bad)
'''

SOLUTION = '''text = """Et1 100
Et2 400
Et3 fast
Et4
Et5 100"""

total = 0
bad = []
for line in text.splitlines():
    parts = line.split()
    if len(parts) < 2:
        bad.append(parts[0])
        continue
    try:
        n = int(parts[1])
    except ValueError:
        bad.append(parts[0])
        continue
    total = total + n

print(total, bad)
'''

LESSON = Lesson(
    id="core-l03",
    title="Bad input: don't crash, report it",
    minutes=8,
    steps=[
        Explain(
            id="core-l03-explain",
            body=(
                "<p>Real output has junk in it: a truncated line, a word where a number should be. Two guards cover almost everything:</p>"
                "<ul><li><b>Too few fields:</b> check <code>len(parts)</code> before using <code>parts[1]</code>. "
                "<code>if len(parts) &lt; 2:</code> means \"this line is too short to have a second field\".</li>"
                "<li><b>Not a number:</b> <code>int(\"jumbo\")</code> raises <code>ValueError</code>. Wrap it in <code>try</code> / <code>except ValueError:</code>.</li></ul>"
                "<p>When a line is bad, <b>remember it and move on</b> with <code>continue</code>. One bad row shouldn't kill the whole report.</p>"
            ),
            example=(
                'text = """Et1 9214\nEt2 jumbo\nEt3\nEt4 1500"""\n'
                'results = {"good": [], "bad": []}\n'
                "for line in text.splitlines():\n"
                "    parts = line.split()\n"
                "    if len(parts) < 2:\n"
                '        results["bad"].append(parts[0])\n'
                "        continue\n"
                "    try:\n"
                "        mtu = int(parts[1])\n"
                "    except ValueError:\n"
                '        results["bad"].append(parts[0])\n'
                "        continue\n"
                '    results["good"].append(parts[0])\n'
                "print(results)\n"
            ),
        ),
        Predict(
            id="core-l03-predict",
            prompt="What does this print?",
            code='parts = "Et4".split()\nprint(len(parts) < 2)',
            options=["True", "False"],
            answer=0,
        ),
        TapFill(
            id="core-l03-tap",
            prompt="Fill the blanks so a word instead of a number is skipped",
            code='for word in ["9214", "jumbo"]:\n    try:\n        mtu = int(word)\n    except {0}:\n        {1}\n    print(mtu)',
            tokens=["ValueError", "KeyError", "continue", "break", "return"],
            answer=["ValueError", "continue"],
        ),
        Reorder(
            id="core-l03-reorder",
            prompt="Put the guards in order so short lines are skipped before anything reads parts[1].",
            setup='text = "Et1 100\\nEt2"',
            lines=[
                "speeds = []",
                "for line in text.splitlines():",
                "    parts = line.split()",
                "    if len(parts) < 2:",
                "        continue",
                "    speeds.append(int(parts[1]))",
            ],
        ),
        AnotherWay(
            id="core-l03-another",
            prompt="Three ways to check a speed is readable. Which ones collect the same ok list?",
            setup='words = ["100", "fast", "400"]',
            target="ok",
            reference="ok = []\nfor w in words:\n    try:\n        ok.append(int(w))\n    except ValueError:\n        continue",
            variants=[
                Variant(code="ok = [int(w) for w in words if w.isdigit()]", same=True,
                        why="isdigit() checks first instead of catching the error. Fine for whole positive numbers."),
                Variant(code="ok = []\nfor w in words:\n    if w.isdigit():\n        ok.append(int(w))", same=True,
                        why="The same isdigit() check written as a loop."),
                Variant(code="ok = [w for w in words if w.isdigit()]", same=False,
                        why="This keeps the text \"100\", not the number 100."),
            ],
            when_to_use="isdigit() is short for simple counters. try / except is safer for anything int() accepts, like -5 or \" 7 \".",
        ),
        Code(
            id="core-l03-code",
            prompt="Fill <code>total</code> with the sum of every readable speed, and <code>bad</code> with the ports whose line can't be read. Don't crash.",
            starter=STARTER,
            solution=SOLUTION,
            checks='check("total", total, 600)\ncheck("bad", bad, ["Et3", "Et4"])\n',
            hints=[
                "Two guards: a line that's too short, then a value that isn't a number.",
                "if len(parts) < 2: bad.append(parts[0]) and continue",
                "try: n = int(parts[1]) / except ValueError: bad.append(parts[0]) and continue. Then total = total + n.",
            ],
        ),
    ],
)
