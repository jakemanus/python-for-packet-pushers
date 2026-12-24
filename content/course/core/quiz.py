"""Core test-out quiz: pass it to skip the Core lessons."""
from pfpp.schema import Code, Predict, SpotBug, TapFill

QUIZ = [
    Predict(
        id="core-quiz-context",
        prompt="What does this print?",
        note=(
            "<ul><li><code>\\n</code> in the config is a line break. The lines under an interface start with spaces.</li>"
            "<li><code>line.split()[1]</code> is the second word, so <code>current</code> holds the interface from the latest <code>interface</code> line.</li>"
            "<li><code>.strip()</code> removes the spaces around a line.</li></ul>"
        ),
        code='config = "interface Et1\\n   mtu 9214\\ninterface Et2\\n   shutdown"\ncurrent = None\nfor line in config.splitlines():\n    if line.startswith("interface "):\n        current = line.split()[1]\n    elif line.strip() == "mtu 9214":\n        print(current)',
        options=["Et1", "Et2", "None"],
        answer=0,
    ),
    TapFill(
        id="core-quiz-guard",
        prompt="Fill the blanks so the line with only one word is skipped and it prints 100, then 400",
        note=(
            "<ul><li><code>len()</code> counts the items in a list. <code>int()</code> turns text into a number.</li>"
            "<li><code>continue</code> skips to the next item in the loop. <code>break</code> stops the whole loop.</li>"
            "<li><code>return</code> only works inside a function.</li></ul>"
        ),
        code='for line in ["Et1 100", "Et2", "Et3 400"]:\n    parts = line.split()\n    if {0}(parts) < 2:\n        {1}\n    print(parts[1])',
        tokens=["len", "int", "continue", "break", "return"],
        answer=["len", "continue"],
    ),
    SpotBug(
        id="core-quiz-return",
        prompt="names(text) should return the first word of every line. It returns only the first line's. Tap the broken line.",
        note="<p><code>return</code> ends the function straight away. Its indentation decides whether it's inside the loop. <code>line.split()[0]</code> is the first word of the line.</p>",
        code='def names(text):\n    out = []\n    for line in text.splitlines():\n        out.append(line.split()[0])\n        return out',
        bug_line=4,
        fixed_line="    return out",
        explanation="return inside the loop hands back after the first line. Line it up with for.",
    ),
    Predict(
        id="core-quiz-nested",
        prompt="What does this print?",
        note="<p>Each pair of square brackets goes one level deeper. A JSON number without quotes becomes a real number, so <code>+</code> adds to it.</p>",
        code='import json\ndata = json.loads(\'{"interfaces": {"Ethernet1": {"mtu": 9214}}}\')\nprint(data["interfaces"]["Ethernet1"]["mtu"] + 1)',
        options=["9215", "92141", "TypeError", "KeyError"],
        answer=0,
    ),
    Predict(
        id="core-quiz-broken",
        prompt="What does this print?",
        note="<p><code>json.loads</code> raises a <code>JSONDecodeError</code> when the text isn't valid JSON, and <code>[{oops</code> isn't. When a line in <code>try</code> raises an error, Python skips the rest of the <code>try</code> and runs the matching <code>except</code>.</p>",
        code='import json\ntry:\n    json.loads("[{oops")\n    print("loaded")\nexcept json.JSONDecodeError:\n    print("broken")',
        options=["broken", "loaded", "loaded broken"],
        answer=0,
    ),
    Code(
        id="core-quiz-code",
        prompt=(
            "Finish <code>down_peers(text)</code> so it <b>returns</b> the IPs of BGP peers whose <code>peerState</code> isn't "
            "<code>Established</code>, as a list. The peers sit under <code>vrfs</code>, then <code>default</code>, then <code>peers</code>, with each IP as a key. "
            "Return <code>None</code> if the text isn't valid JSON: <code>json.loads</code> raises <code>json.JSONDecodeError</code> for that."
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
