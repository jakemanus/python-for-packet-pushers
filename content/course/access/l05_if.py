"""Lesson 5: if, elif, else. Migrated from CoreWeave-Prep lessons.py lesson 5."""
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, SpotBug, TapFill, Variant

LESSON = Lesson(
    id="acc-l05",
    title="Make decisions with if",
    minutes=7,
    steps=[
        Explain(
            id="acc-l05-explain",
            body=(
                "<p><code>if</code> runs its indented lines only when the test is True. <code>elif</code> tries another test, "
                "<code>else</code> catches everything left. Each line ends with a colon.</p>"
                "<ul><li><code>==</code> compares. A single <code>=</code> stores a value. Mixing them up is a classic bug.</li>"
                "<li><code>!=</code> means not equal. <code>and</code>, <code>or</code>, <code>not</code> combine tests.</li>"
                "<li><code>status in [\"notconnect\", \"errdisabled\"]</code> checks several values at once.</li></ul>"
                "<p>Put an <code>if</code> inside a <code>for</code> and you can act differently on every line. Most tasks are exactly that.</p>"
            ),
            example=(
                'status = "notconnect"\n'
                'if status == "connected":\n    print("all good")\n'
                'elif status == "notconnect":\n    print("cable or far end down")\n'
                'else:\n    print("look closer:", status)\n'
            ),
        ),
        Predict(
            id="acc-l05-predict",
            prompt="What does this print?",
            note="<p><code>x in [a, b]</code> is True when <code>x</code> equals one of the items in the list. <code>if</code> runs its indented lines when the test is True, otherwise <code>else</code> runs.</p>",
            code='status = "errdisabled"\nif status in ["notconnect", "errdisabled"]:\n    print("needs attention")\nelse:\n    print("fine")',
            options=["needs attention", "fine", "Nothing at all"],
            answer=0,
        ),
        TapFill(
            id="acc-l05-tap",
            prompt="Fill the blanks so it prints down whenever status is anything other than connected",
            note=(
                "<ul><li><code>if</code> runs its indented lines once, only when the test is True. <code>for</code> loops over items.</li>"
                "<li><code>==</code> tests for equal, <code>!=</code> tests for not equal. A single <code>=</code> stores a value and can't be used as a test.</li></ul>"
            ),
            code='status = "notconnect"\n{0} status {1} "connected":\n    print("down")',
            tokens=["!=", "==", "=", "if", "for"],
            answer=["if", "!="],
        ),
        SpotBug(
            id="acc-l05-bug",
            prompt="This should print page, because s is errdisabled. Instead it stops with a SyntaxError. Tap the broken line.",
            note="<p>A single <code>=</code> stores a value. <code>==</code> tests whether two values are equal, which is what an <code>if</code> needs.</p>",
            code='s = "errdisabled"\nif s = "errdisabled":\n    print("page")',
            bug_line=1,
            fixed_line='if s == "errdisabled":',
            explanation="A single = stores a value and is a SyntaxError inside an if. Comparing needs ==.",
        ),
        AnotherWay(
            id="acc-l05-another",
            prompt="Same decision, written differently. Which ones give the same action for the status shown, and for any other status too?",
            note=(
                "<ul><li><code>A if test else B</code> on one line gives <code>A</code> when the test is True, and <code>B</code> when it's False.</li>"
                "<li>Storing a new value in a variable replaces the old one.</li></ul>"
            ),
            setup='status = "connected"',
            target="action",
            reference='if status == "connected":\n    action = "ignore"\nelse:\n    action = "ticket"',
            variants=[
                Variant(code='action = "ignore" if status == "connected" else "ticket"', same=True,
                        why="A conditional expression: an if/else that fits on one line and gives back a value."),
                Variant(code='action = "ticket"\nif status == "connected":\n    action = "ignore"', same=True,
                        why="Set a default first, then change it when the test is True."),
                Variant(code='action = "ticket" if status == "connected" else "ignore"', same=False,
                        why="The two values are swapped: the first one is what you get when the test is True."),
            ],
            when_to_use="Use the one-line form for a simple either/or value. Use a full if/elif/else as soon as there are three cases or more than one line per case.",
        ),
        Code(
            id="acc-l05-code",
            prompt=(
                "For each status, append an action to <code>actions</code>: <code>\"ignore\"</code> for connected, "
                "<code>\"page\"</code> for errdisabled, <code>\"ticket\"</code> for anything else. Keep them in the same order as <code>statuses</code>."
            ),
            starter='statuses = ["connected", "errdisabled", "notconnect", "disabled"]\n\nactions = []\nfor s in statuses:\n    pass   # replace this line with your if / elif / else\n\nprint(actions)\n',
            solution='statuses = ["connected", "errdisabled", "notconnect", "disabled"]\n\nactions = []\nfor s in statuses:\n    if s == "connected":\n        actions.append("ignore")\n    elif s == "errdisabled":\n        actions.append("page")\n    else:\n        actions.append("ticket")\n\nprint(actions)\n',
            checks='check("actions", actions, ["ignore", "page", "ticket", "ticket"])\n',
            hints=[
                "pass means do nothing; delete it and write an if inside the loop.",
                'if s == "connected": then, indented, actions.append("ignore")',
                'Then elif s == "errdisabled": for page, and else: for ticket.',
            ],
        ),
    ],
)
