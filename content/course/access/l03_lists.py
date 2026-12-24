"""Lesson 3: lists, picking fields out of a line. Migrated from CoreWeave-Prep lessons.py lesson 3."""
from pfpp.schema import Code, Explain, Lesson, Predict, Reorder, SpotBug, TapFill

LESSON = Lesson(
    id="acc-l03",
    title="Pick fields out of a line",
    minutes=6,
    steps=[
        Explain(
            id="acc-l03-explain",
            body=(
                "<p>A <b>list</b> is an ordered row of values in square brackets. <code>.split()</code> gives you one.</p>"
                "<ul><li>Positions start at <b>0</b>: <code>parts[0]</code> is the first field, <code>parts[2]</code> the third.</li>"
                "<li><code>parts[-1]</code> is the last field, handy when you don't know how long the line is.</li>"
                "<li><code>len(parts)</code> counts the items. <code>vlans = []</code> is an empty list; <code>vlans.append(10)</code> adds to the end.</li>"
                "<li><b>Slicing</b> takes a range: <code>word[0:8]</code> is characters 0 up to, not including, 8. <code>word[8:]</code> runs to the end.</li></ul>"
                "<p>Everything split out of CLI text is a string, even <code>\"120\"</code>. To do math, convert it: <code>int(\"120\")</code>.</p>"
            ),
            example=(
                'parts = "Et3 server-a notconnect 10".split()\n'
                "print(parts[0], parts[2], parts[-1])\n"
                "print(len(parts))\n"
                'print("Ethernet12"[8:])\n'
                'print(int("120") + 5)\n'
            ),
        ),
        Predict(
            id="acc-l03-predict",
            prompt="What does this print?",
            note="<p><code>.split()</code> gives a list of the words. Positions count from <b>0</b>, so <code>parts[0]</code> is the first word.</p>",
            code='parts = "10.1.1.2 4 65101 Estab 120".split()\nprint(parts[3])',
            options=["Estab", "65101", "120", "4"],
            answer=0,
        ),
        TapFill(
            id="acc-l03-tap",
            prompt="Fill the blanks so last is the number 120, not the text \"120\"",
            note=(
                "<ul><li><code>.split()</code> gives a list of strings, so the 120 in it is text.</li>"
                "<li><code>int(x)</code> turns text into a number, <code>str(x)</code> turns a number into text, <code>len(x)</code> counts the characters or items.</li>"
                "<li>Positions count from 0. <code>-1</code> means the last item.</li></ul>"
            ),
            code='parts = "Et3 notconnect 120".split()\nlast = {0}(parts[{1}])',
            tokens=["int", "str", "-1", "3", "len"],
            answer=["int", "-1"],
        ),
        Reorder(
            id="acc-l03-reorder",
            prompt="Put the lines in order so it prints ['Et1', 'Et2'].",
            note="<p><code>[]</code> is an empty list, and <code>.append(x)</code> adds <code>x</code> to the end. The list has to exist before you can add to it.</p>",
            lines=["ports = []", 'ports.append("Et1")', 'ports.append("Et2")', "print(ports)"],
        ),
        SpotBug(
            id="acc-l03-bug",
            prompt="a and b are prefix counts copied out of CLI output, so they arrive as text. This should print the total, 220, but it prints 120100. Tap the line that needs fixing.",
            note="<p>Quotes make a string, even around digits, just like values split out of CLI text. <code>+</code> glues two strings together, but adds two numbers. <code>int(x)</code> turns text into a number.</p>",
            code='a = "120"\nb = "100"\ntotal = a + b\nprint(total)',
            bug_line=2,
            fixed_line="total = int(a) + int(b)",
            explanation="Adding two strings glues them together: you'd get 120100. Convert with int() first.",
        ),
        Code(
            id="acc-l03-code",
            prompt=(
                "<code>line</code> is one row of <code>show ip bgp summary</code>. Set <code>neighbor</code> to the first field, "
                "<code>state</code> to the 4th field, and <code>prefixes</code> to the last field <b>as a number</b>."
            ),
            starter='line = "10.1.1.2   4   65101   Estab   120"\nparts = line.split()\n\nneighbor = None\nstate = None\nprefixes = None\n\nprint(neighbor, state, prefixes)\n',
            solution='line = "10.1.1.2   4   65101   Estab   120"\nparts = line.split()\n\nneighbor = parts[0]\nstate = parts[3]\nprefixes = int(parts[-1])\n\nprint(neighbor, state, prefixes)\n',
            checks='check("neighbor", neighbor, "10.1.1.2")\ncheck("state", state, "Estab")\ncheck("prefixes is the number 120", prefixes, 120)\n',
            hints=[
                "The first field is parts[0].",
                "The 4th field is at position 3, because counting starts at 0.",
                "For the number, wrap the last field in int(): prefixes = int(parts[-1])",
            ],
            alternatives=[
                'line = "10.1.1.2   4   65101   Estab   120"\nneighbor, version, asn, state, pfx = line.split()\nprefixes = int(pfx)\n\nprint(neighbor, state, prefixes)\n',
            ],
        ),
    ],
)
