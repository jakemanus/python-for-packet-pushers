"""Core lesson 4: the five bugs. Migrated from CoreWeave-Prep lessons.py lesson 15."""
from pfpp.schema import Code, Explain, Lesson, Predict, SpotBug

VLANS = '''vlans = """VLAN  Name      Status
10    servers   active

20    storage   suspended
30    mgmt      active"""

print(active_vlans(vlans))
'''

STARTER = '''def active_vlans(text):
    results = []
    for line in text.splitlines():
        if not line.strip or line.startswith("VLAN"):
            continue
        parts = line.split()
        if parts[2] == "active":
            results.append(parts[1])
        return results


''' + VLANS

SOLUTION = '''def active_vlans(text):
    results = []
    for line in text.splitlines():
        if not line.strip() or line.startswith("VLAN"):
            continue
        parts = line.split()
        if parts[2] == "active":
            results.append(parts[0])
    return results


''' + VLANS

LESSON = Lesson(
    id="core-l04",
    title="Debugging: the five bugs you'll actually hit",
    minutes=9,
    steps=[
        Explain(
            id="core-l04-explain",
            body=(
                "<p>Almost every bug in this kind of code is one of five. Learn their <b>symptoms</b> so you can spot them fast:</p>"
                "<ul><li><b>Blank lines not skipped</b>, or <code>builtin_function_or_method</code> in an error: missing <code>()</code>, like <code>line.strip</code>.</li>"
                "<li><b>Empty result, no error:</b> the skip check throws everything away. Often <code>text</code> where it should say <code>line</code>.</li>"
                "<li><b>Only the first item comes back:</b> <code>return</code> is indented inside the loop.</li>"
                "<li><b>Too many results:</b> <code>or</code> where you meant <code>and</code>.</li>"
                "<li><b>Right lines, wrong values:</b> wrong index, <code>parts[1]</code> for <code>parts[0]</code>. <code>print(parts)</code> to check.</li></ul>"
                "<p><b>The method:</b> run it, say what you expected versus what you got, add a <code>print</code> where you suspect the problem, fix <b>one</b> thing, run again.</p>"
            ),
            example=(
                'text = "Et1 up\\nEt2 down"\n\n'
                "def first_only(text):\n"
                "    results = []\n"
                "    for line in text.splitlines():\n"
                "        results.append(line.split()[0])\n"
                "        return results\n\n"
                "def fixed(text):\n"
                "    results = []\n"
                "    for line in text.splitlines():\n"
                "        results.append(line.split()[0])\n"
                "    return results\n\n"
                'print("buggy:", first_only(text))\n'
                'print("fixed:", fixed(text))\n'
            ),
        ),
        Predict(
            id="core-l04-predict",
            prompt="What does this print?",
            note="<p><code>return</code> ends the function straight away, even in the middle of a loop. Its indentation decides whether it's inside the loop. <code>line.split()[0]</code> is the first word of the line.</p>",
            code='def ports(text):\n    out = []\n    for line in text.splitlines():\n        out.append(line.split()[0])\n        return out\n\nprint(ports("Et1 up\\nEt2 up\\nEt3 down"))',
            options=["['Et1']", "['Et1', 'Et2', 'Et3']", "[]", "None"],
            answer=0,
        ),
        SpotBug(
            id="core-l04-bug-or",
            prompt="This should keep only ports that are down AND in VLAN 10, so hits should be ['Et2']. It ends up with all three ports. Tap the broken line.",
            note="<p><code>A or B</code> is True when at least one side is True. <code>A and B</code> is True only when both are. Each row holds a port, a VLAN and a status, in that order.</p>",
            code='rows = [("Et1", "10", "up"), ("Et2", "10", "down"), ("Et3", "20", "down")]\nhits = []\nfor port, vlan, status in rows:\n    if vlan == "10" or status == "down":\n        hits.append(port)',
            bug_line=3,
            fixed_line='    if vlan == "10" and status == "down":',
            explanation="Too many results usually means or where you meant and.",
        ),
        SpotBug(
            id="core-l04-bug-text",
            prompt="This should skip the header and leave ports as ['Et1', 'Et2']. It ends up empty, with no error. Tap the broken line.",
            note=(
                "<ul><li><code>text</code> is the whole printout. <code>line</code> is one line of it. <code>\\n</code> is a line break.</li>"
                "<li><code>.startswith(\"Port\")</code> is True when a string begins with Port.</li>"
                "<li><code>continue</code> skips the rest of the loop for that line.</li></ul>"
            ),
            code='text = "Port Status\\nEt1 up\\nEt2 down"\nports = []\nfor line in text.splitlines():\n    if text.startswith("Port"):\n        continue\n    ports.append(line.split()[0])',
            bug_line=3,
            fixed_line='    if line.startswith("Port"):',
            explanation="text always starts with Port, so every line is skipped. The check should look at line.",
        ),
        Code(
            id="core-l04-code",
            prompt="<code>active_vlans</code> should return the VLAN IDs (first column, as text) whose Status is active: <code>['10', '30']</code>. It has <b>three</b> bugs. Fix them one at a time.",
            starter=STARTER,
            solution=SOLUTION,
            checks='check("active_vlans", active_vlans(vlans), ["10", "30"])\n',
            hints=[
                "Run it first. Which symptom do you see? Only one item, or a crash on the blank line?",
                "line.strip needs () to actually strip. And return is inside the loop.",
                "parts[1] is the name. The VLAN ID is parts[0].",
            ],
        ),
    ],
)
