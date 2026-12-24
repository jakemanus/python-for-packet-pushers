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
            note="<p><code>.split()</code> gives a list of the words. <code>len()</code> counts them. A comparison like <code>&lt;</code> gives <code>True</code> or <code>False</code>.</p>",
            code='parts = "Et4".split()\nprint(len(parts) < 2)',
            options=["True", "False"],
            answer=0,
        ),
        TapFill(
            id="core-l03-tap",
            prompt="Fill the blanks so it skips the word that isn't a number and prints the other two: 9214, then 1500",
            note=(
                "<ul><li><code>int(\"jumbo\")</code> raises a <code>ValueError</code>. A missing dict key raises a <code>KeyError</code>.</li>"
                "<li><code>continue</code> skips to the next item in the loop. <code>break</code> stops the whole loop.</li>"
                "<li><code>return</code> only works inside a function.</li></ul>"
            ),
            code='for word in ["9214", "jumbo", "1500"]:\n    try:\n        mtu = int(word)\n    except {0}:\n        {1}\n    print(mtu)',
            tokens=["ValueError", "KeyError", "continue", "break", "return"],
            answer=["ValueError", "continue"],
        ),
        Reorder(
            id="core-l03-reorder",
            prompt="Put the lines in order so it skips lines that are too short and prints the speeds: [100]",
            note=(
                "<ul><li><code>\\n</code> is a line break. The second line, <code>Et2</code>, has only one word.</li>"
                "<li><code>parts[1]</code> crashes when there's no second word.</li>"
                "<li><code>len(parts)</code> counts the words, and <code>continue</code> skips to the next line.</li></ul>"
            ),
            setup='text = "Et1 100\\nEt2"',
            lines=[
                "speeds = []",
                "for line in text.splitlines():",
                "    parts = line.split()",
                "    if len(parts) < 2:",
                "        continue",
                "    speeds.append(int(parts[1]))",
                "print(speeds)",
            ],
        ),
        AnotherWay(
            id="core-l03-another",
            prompt="Different ways to keep only the readable speeds. Which ones give the same ok list?",
            note=(
                "<ul><li><code>int(w)</code> turns text into a number, and raises a <code>ValueError</code> if it can't.</li>"
                "<li><code>w.isdigit()</code> is True when every character is a digit. It doesn't change <code>w</code>.</li>"
                "<li><code>[f(w) for w in words if test]</code> keeps the items that pass, and does <code>f</code> to each one.</li>"
                "<li>The text <code>\"100\"</code> and the number <code>100</code> are not the same.</li></ul>"
            ),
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
            prompt="Each line should be a port, then a speed. Set <code>total</code> to the sum of the speeds that are numbers. Put a port in <code>bad</code> when its speed is missing or isn't a number (here Et3 and Et4). Don't crash.",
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
