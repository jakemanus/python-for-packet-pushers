"""Distribution test-out quiz: pass it to skip the Distribution lessons."""
from pfpp.schema import Code, Predict, SpotBug, TapFill

QUIZ = [
    Predict(
        id="dist-quiz-skip",
        prompt="What does this print?",
        note=(
            "<ul><li><code>\\n</code> is a line break, and two in a row leave a blank line between them.</li>"
            "<li><code>not line.strip()</code> is True for a blank line.</li>"
            "<li><code>continue</code> skips the rest of the loop for that line.</li></ul>"
        ),
        code='text = "Port Status\\n\\nEt1 connected\\nEt2 notconnect"\nn = 0\nfor line in text.splitlines():\n    if not line.strip() or line.startswith("Port"):\n        continue\n    n = n + 1\nprint(n)',
        options=["2", "3", "4"],
        answer=0,
    ),
    Predict(
        id="dist-quiz-get",
        prompt="What does this print?",
        note="<p><code>d.get(key, x)</code> gives the value for the key, or <code>x</code> when the key isn't in the dict.</p>",
        code='mac_table = {"aa:01": "Et3"}\nprint(mac_table.get("aa:02", "flood"))',
        options=["flood", "None", "KeyError", "Et3"],
        answer=0,
    ),
    TapFill(
        id="dist-quiz-count",
        prompt="Fill the blanks so counts ends up as {'Et5': 2, 'Et9': 1}. A port seen for the first time has a count of 0 before you add one.",
        note="<p><code>d.get(key, x)</code> gives the value for the key, or <code>x</code> when the key isn't there yet. <code>.items()</code> gives all the pairs. <code>None</code> means \"nothing\", and you can't add 1 to it.</p>",
        code='counts = {}\nfor p in ["Et5", "Et9", "Et5"]:\n    counts[p] = counts.{0}(p, {1}) + 1',
        tokens=["get", "items", "0", "1", "None"],
        answer=["get", "0"],
    ),
    SpotBug(
        id="dist-quiz-return",
        prompt="result should end up as True, but it ends up as None. Tap the broken line.",
        note="<p><code>print</code> shows a value on screen but hands nothing back. <code>return</code> hands it back to the line that called the function. A function without <code>return</code> gives <code>None</code>.</p>",
        code='def is_bad(status):\n    print(status in ["notconnect", "errdisabled"])\n\nresult = is_bad("notconnect")',
        bug_line=1,
        fixed_line='    return status in ["notconnect", "errdisabled"]',
        explanation="print shows the answer but doesn't hand it back. return does.",
    ),
    Predict(
        id="dist-quiz-error",
        prompt="This catches an error and prints its name. Which one?",
        note=(
            "<ul><li><code>IndexError</code>: a list position that doesn't exist.</li>"
            "<li><code>KeyError</code>: a dict key that doesn't exist.</li>"
            "<li><code>ValueError</code>: the right type but a value that can't be used, such as text that isn't a number given to <code>int()</code>.</li>"
            "<li><code>TypeError</code>: types that don't work together, such as text plus a number.</li></ul>"
        ),
        code='try:\n    int("routed")\nexcept Exception as e:\n    print(type(e).__name__)',
        options=["ValueError", "TypeError", "KeyError", "IndexError"],
        answer=0,
    ),
    Code(
        id="dist-quiz-code",
        prompt=(
            "Finish <code>vlan_counts(text)</code> so it <b>returns</b> a dict of how many ports are in each VLAN (VLAN as a number). Each line is a port, then its VLAN. "
            "Skip blank lines and lines whose VLAN isn't a number, like <code>routed</code>. For this <code>text</code> the answer is <code>{10: 2, 20: 1}</code>, and empty text gives an empty dict."
        ),
        starter='def vlan_counts(text):\n    counts = {}\n    # your loop here\n    return counts\n\n\ntext = """Et1 10\nEt2 20\n\nEt3 routed\nEt4 10"""\nprint(vlan_counts(text))\n',
        solution='def vlan_counts(text):\n    counts = {}\n    for line in text.splitlines():\n        if not line.strip():\n            continue\n        port, vlan = line.split()\n        try:\n            v = int(vlan)\n        except ValueError:\n            continue\n        counts[v] = counts.get(v, 0) + 1\n    return counts\n\n\ntext = """Et1 10\nEt2 20\n\nEt3 routed\nEt4 10"""\nprint(vlan_counts(text))\n',
        checks='check("vlan_counts", vlan_counts(text), {10: 2, 20: 1})\ncheck("empty text", vlan_counts(""), {})\n',
        hints=[
            "Skip blank lines with continue, then unpack port, vlan = line.split().",
            "Wrap int(vlan) in try / except ValueError: continue.",
            "Count with counts[v] = counts.get(v, 0) + 1.",
        ],
    ),
]
