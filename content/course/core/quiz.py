"""Core test-out quiz: pass it to skip the Core lessons."""
from pfpp.schema import Code, Predict, SpotBug, TapFill

QUIZ = [
    Predict(
        id="core-quiz-context",
        prompt="What does this print?",
        code='config = "interface Et1\\n   mtu 9214\\ninterface Et2\\n   shutdown"\ncurrent = None\nfor line in config.splitlines():\n    if line.startswith("interface "):\n        current = line.split()[1]\n    elif line.strip() == "mtu 9214":\n        print(current)',
        options=["Et1", "Et2", "None"],
        answer=0,
    ),
    TapFill(
        id="core-quiz-guard",
        prompt="Fill the blanks so short lines are skipped",
        code='for line in ["Et1 100", "Et2"]:\n    parts = line.split()\n    if {0}(parts) < 2:\n        {1}\n    print(parts[1])',
        tokens=["len", "int", "continue", "break", "return"],
        answer=["len", "continue"],
    ),
    SpotBug(
        id="core-quiz-return",
        prompt="Only the first port comes back. Tap the broken line.",
        code='def names(text):\n    out = []\n    for line in text.splitlines():\n        out.append(line.split()[0])\n        return out',
        bug_line=4,
        fixed_line="    return out",
        explanation="return inside the loop hands back after the first line. Line it up with for.",
    ),
    Predict(
        id="core-quiz-nested",
        prompt="What does this print?",
        code='import json\ndata = json.loads(\'{"interfaces": {"Ethernet1": {"mtu": 9214}}}\')\nprint(data["interfaces"]["Ethernet1"]["mtu"] + 1)',
        options=["9215", "92141", "TypeError", "KeyError"],
        answer=0,
    ),
    Predict(
        id="core-quiz-broken",
        prompt="What does this print?",
        code='import json\ntry:\n    json.loads("[{oops")\n    print("loaded")\nexcept json.JSONDecodeError:\n    print("broken")',
        options=["broken", "loaded", "loaded broken"],
        answer=0,
    ),
    Code(
        id="core-quiz-code",
        prompt=(
            "Finish <code>down_peers(text)</code> so it <b>returns</b> the IPs of BGP peers whose <code>peerState</code> isn't "
            "<code>Established</code>. Return <code>None</code> if the text isn't valid JSON."
        ),
        starter='import json\n\n\ndef down_peers(text):\n    # your code here\n    return []\n\n\ntext = \'{"vrfs": {"default": {"peers": {"10.0.0.1": {"peerState": "Established"}, "10.0.0.2": {"peerState": "Active"}}}}}\'\nprint(down_peers(text))\n',
        solution='import json\n\n\ndef down_peers(text):\n    try:\n        data = json.loads(text)\n    except json.JSONDecodeError:\n        return None\n    out = []\n    for ip, info in data["vrfs"]["default"]["peers"].items():\n        if info["peerState"] != "Established":\n            out.append(ip)\n    return out\n\n\ntext = \'{"vrfs": {"default": {"peers": {"10.0.0.1": {"peerState": "Established"}, "10.0.0.2": {"peerState": "Active"}}}}}\'\nprint(down_peers(text))\n',
        checks='check("down_peers", down_peers(text), ["10.0.0.2"])\ncheck("broken JSON gives None", down_peers("{nope"), None)\n',
        hints=[
            "Load safely with try / except json.JSONDecodeError: return None.",
            'The peers are at data["vrfs"]["default"]["peers"]. Loop with .items().',
            'if info["peerState"] != "Established": out.append(ip)',
        ],
    ),
]
