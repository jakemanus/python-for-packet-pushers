"""Distribution test-out quiz: pass it to skip the Distribution lessons."""
from pfpp.schema import Code, Predict, SpotBug, TapFill

QUIZ = [
    Predict(
        id="dist-quiz-skip",
        prompt="What does this print?",
        code='text = "Port Status\\n\\nEt1 connected\\nEt2 notconnect"\nn = 0\nfor line in text.splitlines():\n    if not line.strip() or line.startswith("Port"):\n        continue\n    n = n + 1\nprint(n)',
        options=["2", "3", "4"],
        answer=0,
    ),
    Predict(
        id="dist-quiz-get",
        prompt="What does this print?",
        code='mac_table = {"aa:01": "Et3"}\nprint(mac_table.get("aa:02", "flood"))',
        options=["flood", "None", "KeyError", "Et3"],
        answer=0,
    ),
    TapFill(
        id="dist-quiz-count",
        prompt="Fill the blanks to count each port",
        code='counts = {}\nfor p in ["Et5", "Et9", "Et5"]:\n    counts[p] = counts.{0}(p, {1}) + 1',
        tokens=["get", "items", "0", "1", "None"],
        answer=["get", "0"],
    ),
    SpotBug(
        id="dist-quiz-return",
        prompt="The test gets None back from is_bad. Tap the broken line.",
        code='def is_bad(status):\n    print(status in ["notconnect", "errdisabled"])\n\nresult = is_bad("notconnect")',
        bug_line=1,
        fixed_line='    return status in ["notconnect", "errdisabled"]',
        explanation="print shows the answer but doesn't hand it back. return does.",
    ),
    Predict(
        id="dist-quiz-error",
        prompt="Which error does this raise?",
        code='try:\n    int("routed")\nexcept Exception as e:\n    print(type(e).__name__)',
        options=["ValueError", "TypeError", "KeyError", "IndexError"],
        answer=0,
    ),
    Code(
        id="dist-quiz-code",
        prompt=(
            "Finish <code>vlan_counts(text)</code> so it <b>returns</b> a dict of how many ports are in each VLAN (VLAN as a number). "
            "Skip blank lines and lines whose VLAN isn't a number, like <code>routed</code>."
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
