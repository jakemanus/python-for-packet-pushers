"""Distribution lesson 3: counting. Migrated from CoreWeave-Prep lessons.py lesson 8."""
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, Reorder, TapFill, Variant

LESSON = Lesson(
    id="dist-l03",
    title="Count things",
    minutes=7,
    steps=[
        Explain(
            id="dist-l03-explain",
            body=(
                "<p>\"Which interfaces flapped more than twice?\" is a counting question. Two ways:</p>"
                "<ul><li><b>By hand with a dict:</b> <code>counts[x] = counts.get(x, 0) + 1</code>. "
                "Read it as \"take the count so far (0 if new), add one\".</li>"
                "<li><b>Counter</b> does the same in one line: <code>from collections import Counter</code>, then <code>Counter(my_list)</code>. "
                "<code>.most_common(1)</code> gives the top one.</li></ul>"
                "<p><code>sorted(my_list)</code> gives a sorted copy. Sort your output so two runs of a report are easy to compare, whatever order the input came in.</p>"
            ),
            example=(
                'statuses = ["connected", "notconnect", "connected", "errdisabled", "connected"]\n'
                "counts = {}\n"
                "for s in statuses:\n"
                "    counts[s] = counts.get(s, 0) + 1\n"
                "print(counts)\n"
                "from collections import Counter\n"
                "c = Counter(statuses)\n"
                'print(c["connected"])\n'
                "print(c.most_common(1))\n"
                'print(sorted(["Et9", "Et2", "Et5"]))\n'
            ),
        ),
        Predict(
            id="dist-l03-predict",
            prompt="What does this print?",
            note="<p><code>counts.get(p, 0)</code> gives the count so far, or 0 when <code>p</code> isn't in the dict yet. So the line in the loop adds one to that port's count.</p>",
            code='counts = {}\nfor p in ["Et5", "Et9", "Et5"]:\n    counts[p] = counts.get(p, 0) + 1\nprint(counts["Et5"])',
            options=["2", "1", "3", "KeyError"],
            answer=0,
        ),
        TapFill(
            id="dist-l03-tap",
            prompt="Fill the blanks so counts ends up as {'up': 2, 'down': 1}. A status seen for the first time has a count of 0 before you add one.",
            note="<p><code>d.get(key, x)</code> gives the value for the key, or <code>x</code> when the key isn't there yet. <code>.items()</code> gives all the pairs. <code>None</code> means \"nothing\", and you can't add 1 to it.</p>",
            code='counts = {}\nfor s in ["up", "down", "up"]:\n    counts[s] = counts.{0}(s, {1}) + 1',
            tokens=["get", "items", "0", "1", "None"],
            answer=["get", "0"],
        ),
        Reorder(
            id="dist-l03-reorder",
            prompt="counts says how often each port went down. Put the lines in order so it prints the ports that went down 2 or more times, sorted: ['Et5', 'Et9']",
            note=(
                "<ul><li><code>.items()</code> gives each port with its count, here as <code>port</code> and <code>n</code>.</li>"
                "<li><code>&gt;=</code> means \"at least\".</li>"
                "<li><code>sorted()</code> gives a list in alphabetical order.</li></ul>"
            ),
            lines=[
                "flappers = []",
                "for port, n in counts.items():",
                "    if n >= 2:",
                "        flappers.append(port)",
                "print(sorted(flappers))",
            ],
            setup='counts = {"Et9": 2, "Et2": 1, "Et5": 3}',
        ),
        AnotherWay(
            id="dist-l03-another",
            prompt="Counting by hand or with Counter. Which ones end up with the same counts?",
            note=(
                "<ul><li><code>counts.get(port, 0)</code> gives the count so far, or 0 for a new port.</li>"
                "<li><code>Counter(my_list)</code> counts how often each item appears. It's a kind of dict, and Python says it equals (<code>==</code>) a normal dict with the same counts, so treat that as the same.</li>"
                "<li><code>x += 1</code> means <code>x = x + 1</code>.</li></ul>"
            ),
            setup='downs = ["Et5", "Et9", "Et5", "Et2"]',
            target="counts",
            reference="counts = {}\nfor port in downs:\n    counts[port] = counts.get(port, 0) + 1",
            variants=[
                Variant(code="from collections import Counter\ncounts = Counter(downs)", same=True,
                        why="Counter is a dict that counts for you. It compares equal to the hand-built dict."),
                Variant(code="counts = {}\nfor port in downs:\n    if port in counts:\n        counts[port] += 1\n    else:\n        counts[port] = 1", same=True,
                        why="The long way: check whether the key exists before adding one."),
                Variant(code="counts = {}\nfor port in downs:\n    counts[port] = 1", same=False,
                        why="This only records that each port appeared, so Et5 ends up 1, not 2."),
            ],
            when_to_use="Counter is the quickest in real scripts. Know the .get(x, 0) + 1 version too: you'll meet it in plenty of existing scripts.",
        ),
        Code(
            id="dist-l03-code",
            prompt=(
                "<code>downs</code> lists every interface that went down, one entry per event. "
                "Make <code>flappers</code> a <b>sorted</b> list of the interfaces that went down 2 or more times."
            ),
            starter='downs = ["Et5", "Et9", "Et5", "Et2", "Et5", "Et9"]\n\ncounts = {}\n# count here\n\nflappers = []\n# pick the ones with 2 or more here\n\nprint(counts)\nprint(flappers)\n',
            solution='downs = ["Et5", "Et9", "Et5", "Et2", "Et5", "Et9"]\n\ncounts = {}\nfor port in downs:\n    counts[port] = counts.get(port, 0) + 1\n\nflappers = []\nfor port, n in counts.items():\n    if n >= 2:\n        flappers.append(port)\nflappers = sorted(flappers)\n\nprint(counts)\nprint(flappers)\n',
            checks='check("flappers", flappers, ["Et5", "Et9"])\n',
            hints=[
                "Count with counts[port] = counts.get(port, 0) + 1 inside a loop over downs.",
                "Then loop with for port, n in counts.items(): and append when n >= 2.",
                "Finish with flappers = sorted(flappers).",
            ],
            alternatives=[
                'from collections import Counter\n\ndowns = ["Et5", "Et9", "Et5", "Et2", "Et5", "Et9"]\n\ncounts = Counter(downs)\nflappers = sorted(port for port, n in counts.items() if n >= 2)\n\nprint(counts)\nprint(flappers)\n',
            ],
        ),
    ],
)
