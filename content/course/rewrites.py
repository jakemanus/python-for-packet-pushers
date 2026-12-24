"""Rewrite cards for review (spec 20c): an old code answer, already working, to write again in another style.

A card starts from its lesson step's own solution, so the two stay in step. `before` and `after` are
(old, new) text swaps: `before` turns that solution into the version the learner starts from (none: the
solution itself), `after` turns that solution into the answer (none: the solution itself).
Each note shows the style on other data, so no card relies on remembering a lesson.
"""
import html

from course.access import ACCESS
from course.core import CORE
from course.distribution import DISTRIBUTION
from pfpp.schema import Code, Rewrite

STEPS = {
    s.id: s
    for u in (ACCESS, DISTRIBUTION, CORE)
    for s in [*(s for l in u.lessons for s in l.steps), *u.quiz]
    if isinstance(s, Code)
}


def _swap(card, code, swaps):
    for old, new in swaps:
        if old not in code:
            raise ValueError(f"{card}: the lesson's solution no longer contains {old!r}")
        code = code.replace(old, new)
    return code


def _card(id, of, ask, goal, note, example, hints, when_to_use, uses=(), avoids=(), before=(), after=()):
    step = STEPS[of]
    return Rewrite(
        id=id, of=of,
        prompt=f"<p><b>Write it another way.</b> This answer already works. {ask}</p><p>{goal}</p>",
        note=f"{note}<pre><code>{html.escape(example, quote=False)}</code></pre>",
        starter=_swap(id, step.solution, before), solution=_swap(id, step.solution, after),
        checks=step.checks, setup=step.setup, given=step.given,
        uses=list(uses), avoids=list(avoids), hints=hints, when_to_use=when_to_use,
    )


LIST_COMP = "<p>A <b>list comprehension</b> builds a whole list in one line: what to keep, then the loop, then an optional <code>if</code>. It replaces the empty list, the <code>for</code> and the <code>append</code>.</p>"
DICT_COMP = "<p>A <b>dict comprehension</b> builds a whole dict in one line: <code>key: value</code>, then the loop, inside braces. It replaces the empty dict and the <code>for</code> loop that fills it.</p>"
WHEN_COMP = "Use a comprehension when the loop only picks or converts items. Keep the plain loop when each item needs several steps."

REWRITES = [
    # ---------------------------------------------------------------- access
    _card(
        "rw-acc-l01-format", "acc-l01-code",
        ask="Build <code>msg</code> with <code>.format()</code> instead of the f-string.",
        goal="<code>msg</code> should still be <code>\"spine2 uses AS65001\"</code>, with both values taken from the variables.",
        note="<p><code>.format()</code> goes after a normal string, with no <code>f</code> in front. Each empty <code>{}</code> is filled by the next value in the brackets. Numbers are fine as they are.</p>",
        example='port = "Et7"\nvlan = 30\ntext = "{} is in VLAN {}".format(port, vlan)\n# text is "Et7 is in VLAN 30"',
        hints=["Take the f away and leave empty braces: \"{} uses AS{}\"", "Then add .format(device, asn) right after the closing quote."],
        when_to_use="Use f-strings in new code: each value sits where it's used. You'll meet .format() in older scripts, and it suits a template you fill in later.",
        uses=[".format()"], avoids=["an f-string"],
        after=[('f"{device} uses AS{asn}"', '"{} uses AS{}".format(device, asn)')],
    ),
    _card(
        "rw-acc-l02-steps", "acc-l02-code",
        ask="Split the chained line into separate steps, one method per line, with a variable in between.",
        goal="<code>clean</code> should still be <code>\"et5   connected\"</code> (no outer spaces, all lowercase), and <code>words</code> stays as it is.",
        note="<p><b>Chained methods</b> run left to right, each on the result of the one before. You can store each result in its own variable instead.</p>",
        example='# chained\nname = " Leaf1.lab ".strip().upper()\n\n# one step at a time\ntrimmed = " Leaf1.lab ".strip()\nname = trimmed.upper()',
        hints=["First line: stripped = raw.strip()", "Second line: call .lower() on stripped and store it in clean."],
        when_to_use="Chain two or three short steps. Use separate variables when you want to print the middle result, which makes debugging easier.",
        avoids=["chained methods"],
        after=[("clean = raw.strip().lower()", "stripped = raw.strip()\nclean = stripped.lower()")],
    ),
    _card(
        "rw-acc-l02-chain", "acc-l02-code",
        ask="Chain the two steps for <code>clean</code> into one line, without the <code>stripped</code> variable.",
        goal="<code>clean</code> should still be <code>\"et5   connected\"</code> (no outer spaces, all lowercase), and <code>words</code> stays as it is.",
        note="<p>A method can be called straight on the result of another one. Python runs the <b>chain</b> from left to right.</p>",
        example='# one step at a time\ntrimmed = " Leaf1.lab ".strip()\nname = trimmed.upper()\n\n# chained\nname = " Leaf1.lab ".strip().upper()',
        hints=["Start from raw and add .strip()", "Then add the second method straight after the brackets of the first."],
        when_to_use="Chain two or three short steps. Use separate variables when you want to print the middle result, which makes debugging easier.",
        uses=["chained methods"],
        before=[("clean = raw.strip().lower()", "stripped = raw.strip()\nclean = stripped.lower()")],
    ),
    _card(
        "rw-acc-l03-unpack", "acc-l03-code",
        ask="Use unpacking to name all five fields at once, instead of picking them by position.",
        goal="<code>neighbor</code> should still be <code>\"10.1.1.2\"</code>, <code>state</code> <code>\"Estab\"</code> and <code>prefixes</code> the number <code>120</code>. The five fields are the neighbor, the BGP version, the AS number, the state and the prefix count.",
        note="<p><b>Unpacking</b> puts several names on the left of one <code>=</code>. Each takes one item from the list, in order. There must be exactly as many names as items, or Python raises a ValueError. The values stay text until you convert them with <code>int()</code>.</p>",
        example='port, status, vlan = "Et1 up 10".split()\n# port is "Et1", status is "up", vlan is the text "10"',
        hints=["The left side needs five names with commas between them, even for the fields you won't use.", "neighbor, version, asn, state, pfx = line.split()  and then turn pfx into a number for prefixes."],
        when_to_use="Unpack when every line has the same number of fields: the names explain themselves. Use positions like parts[0] and parts[-1] when the number of fields varies.",
        uses=["unpacking"],
        after=[("parts = line.split()\n\nneighbor = parts[0]\nstate = parts[3]\nprefixes = int(parts[-1])", "\nneighbor, version, asn, state, pfx = line.split()\nprefixes = int(pfx)")],
    ),
    _card(
        "rw-acc-l04-comp", "acc-l04-code",
        ask="Replace the <code>for</code> loop with a list comprehension.",
        goal="<code>vlans</code> should still be the second word of each line as a number: <code>[10, 20, 10, 30]</code>.",
        note=LIST_COMP,
        example='text = "leaf1 4\\nleaf2 8"   # \\n is a line break\nnames = [line.split()[0] for line in text.splitlines()]\n# names is ["leaf1", "leaf2"]',
        hints=["The loop part goes last, inside the brackets: for line in text.splitlines()", "The front part is what you would have appended: int(line.split()[1])"],
        when_to_use=WHEN_COMP,
        uses=["a list comprehension"], avoids=["a for loop"],
        after=[("vlans = []\nfor line in text.splitlines():\n    parts = line.split()\n    vlans.append(int(parts[1]))", "vlans = [int(line.split()[1]) for line in text.splitlines()]")],
    ),
    _card(
        "rw-acc-l05-get", "acc-l05-code",
        ask="Replace the <code>if</code> / <code>elif</code> / <code>else</code> with a dict and <code>.get()</code>. Keep the loop.",
        goal="<code>actions</code> should still have <code>\"ignore\"</code> for connected, <code>\"page\"</code> for errdisabled and <code>\"ticket\"</code> for anything else.",
        note="<p>A dict can hold the answer for each value. <code>d.get(key, default)</code> looks up <code>key</code> and gives <code>default</code> when it isn't in the dict, so the default does the job of <code>else</code>.</p>",
        example='colors = {"up": "green", "down": "amber"}\ncolors.get("up", "grey")        # "green"\ncolors.get("testing", "grey")   # "grey"',
        hints=["Above the loop, make a dict with two entries: connected and errdisabled, each with its action.", "Inside the loop, append one lookup: the dict's .get(s, \"ticket\")"],
        when_to_use="Use a dict when each value simply maps to an answer: adding a case is one more entry. Use if when the conditions are more than \"equals this\".",
        uses=[".get()"], avoids=["an if statement"],
        after=[
            ("actions = []", 'action_for = {"connected": "ignore", "errdisabled": "page"}\nactions = []'),
            ('    if s == "connected":\n        actions.append("ignore")\n    elif s == "errdisabled":\n        actions.append("page")\n    else:\n        actions.append("ticket")', '    actions.append(action_for.get(s, "ticket"))'),
        ],
    ),
    _card(
        "rw-acc-quiz-comp", "acc-quiz-code",
        ask="Replace the <code>for</code> loop with a list comprehension that has an <code>if</code>.",
        goal="<code>bad</code> should still be the port (first word) of every line whose last word is not <code>connected</code>: <code>[\"Et2\", \"Et4\"]</code>.",
        note=LIST_COMP,
        example='rows = ["leaf1 ok", "leaf2 failed"]\nfailed = [row.split()[0] for row in rows if row.split()[-1] == "failed"]\n# failed is ["leaf2"]',
        hints=["Three parts inside the brackets: line.split()[0], then the for, then the if.", "The if part: if line.split()[-1] != \"connected\""],
        when_to_use=WHEN_COMP,
        uses=["a list comprehension"], avoids=["a for loop"],
        after=[('bad = []\nfor line in text.splitlines():\n    parts = line.split()\n    if parts[-1] != "connected":\n        bad.append(parts[0])', 'bad = [line.split()[0] for line in text.splitlines() if line.split()[-1] != "connected"]')],
    ),
    # ---------------------------------------------------------------- distribution
    _card(
        "rw-dist-l01-comp", "dist-l01-code",
        ask="Replace the <code>for</code> loop with a list comprehension that has an <code>if</code>.",
        goal="<code>went_down</code> should still be the interface (second word) of every line that ends in <code>down</code>: <code>[\"Et5\", \"Et9\"]</code>.",
        note=LIST_COMP + "<p><code>line.endswith(\"down\")</code> is True only for lines that end with that word, so blank lines and the comment are left out without a separate check.</p>",
        example='rows = ["Et1 mtu 9214", "", "Et2 mtu 1500"]\nsmall = [row.split()[0] for row in rows if row.endswith("1500")]\n# small is ["Et2"]',
        hints=["The if part: if line.endswith(\"down\")", "The front part is the second word: line.split()[1]"],
        when_to_use=WHEN_COMP,
        uses=["a list comprehension"], avoids=["a for loop"],
        after=[('went_down = []\nfor line in log.splitlines():\n    if not line.strip() or line.startswith("#"):\n        continue\n    time, port, event = line.split()\n    if event == "down":\n        went_down.append(port)', 'went_down = [line.split()[1] for line in log.splitlines() if line.endswith("down")]')],
    ),
    _card(
        "rw-dist-l02-comp", "dist-l02-code",
        ask="Replace the <code>for</code> loop with a dict comprehension.",
        goal="<code>port_vlan</code> should still map each port (first word) to its VLAN (second word, as text), and <code>vlan_of_et2</code> stays <code>\"20\"</code>.",
        note=DICT_COMP,
        example='rows = ["leaf1 dc1", "leaf2 dc2"]\nsite = {row.split()[0]: row.split()[1] for row in rows}\n# site is {"leaf1": "dc1", "leaf2": "dc2"}',
        hints=["The key is line.split()[0] and the value is line.split()[1], with a colon between them.", "Then the loop, still inside the braces: for line in text.splitlines()"],
        when_to_use=WHEN_COMP,
        uses=["a dict comprehension"], avoids=["a for loop"],
        after=[("port_vlan = {}\nfor line in text.splitlines():\n    port, vlan = line.split()\n    port_vlan[port] = vlan", "port_vlan = {line.split()[0]: line.split()[1] for line in text.splitlines()}")],
    ),
    _card(
        "rw-dist-l02-get", "dist-l02-code",
        ask="Look Et2 up with <code>.get()</code> instead of square brackets. Keep the loop as it is.",
        goal="<code>vlan_of_et2</code> should still be the text <code>\"20\"</code>.",
        note="<p><code>d[key]</code> crashes with a KeyError when the key is missing. <code>d.get(key)</code> gives <code>None</code> instead, and <code>d.get(key, default)</code> gives your default.</p>",
        example='site = {"leaf1": "dc1"}\nsite.get("leaf1")              # "dc1"\nsite.get("leaf9", "unknown")   # "unknown"',
        hints=["Only the vlan_of_et2 line changes.", "Swap the square brackets for .get(\"Et2\")"],
        when_to_use="Use d[key] when the key must be there, so a missing one is a loud error. Use .get() when missing is normal, like a MAC that hasn't been learned yet.",
        uses=[".get()"],
        after=[('port_vlan["Et2"]', 'port_vlan.get("Et2")')],
    ),
    _card(
        "rw-dist-l03-counter", "dist-l03-code",
        ask="Count with <code>Counter</code> instead of the first loop. The second loop can stay.",
        goal="<code>flappers</code> should still be the sorted interfaces that appear 2 or more times: <code>[\"Et5\", \"Et9\"]</code>.",
        note="<p><code>Counter(items)</code> counts how often each item appears and gives you a dict of the counts, so <code>.items()</code> works on it. It has to be imported first.</p>",
        example='from collections import Counter\n\nsites = Counter(["dc1", "dc2", "dc1"])\nsites["dc1"]   # 2',
        hints=["Put this at the top: from collections import Counter", "Then one line replaces counts = {} and the first loop: counts = Counter(downs)"],
        when_to_use="Use Counter when all you do is count. Use a dict with .get() when you also add up other numbers, or can't rely on an import.",
        uses=["Counter()"],
        after=[
            ("downs = [", "from collections import Counter\n\ndowns = ["),
            ("counts = {}\nfor port in downs:\n    counts[port] = counts.get(port, 0) + 1", "counts = Counter(downs)"),
        ],
    ),
    _card(
        "rw-dist-l04-ifexp", "dist-l04-code",
        ask="Replace the <code>if</code> statement with a conditional expression, so the function has a single <code>return</code>.",
        goal="<code>short_name</code> should still turn <code>\"Ethernet12\"</code> into <code>\"Et12\"</code> and leave other names, like <code>\"Et3\"</code>, unchanged.",
        note="<p>A <b>conditional expression</b> chooses between two values in one line: <code>A if condition else B</code> is <code>A</code> when the condition is true and <code>B</code> when it isn't.</p>",
        example='def label(up):\n    return "in service" if up else "down"\n\nlabel(True)    # "in service"\nlabel(False)   # "down"',
        hints=["Start with return, then the value for names that begin with Ethernet: \"Et\" + port[8:]", "Then: if port.startswith(\"Ethernet\") else port"],
        when_to_use="Use a conditional expression to choose between two short values. Use a full if when a branch does more than give a value.",
        uses=["a conditional expression"], avoids=["an if statement"],
        after=[('    if port.startswith("Ethernet"):\n        return "Et" + port[8:]\n    return port', '    return "Et" + port[8:] if port.startswith("Ethernet") else port')],
    ),
    _card(
        "rw-dist-l05-with", "dist-l05-code",
        ask="Open the file with a <code>with</code> block, so you don't need <code>f.close()</code>.",
        goal="<code>port_count</code> should still be <code>7</code>, the number of interface lines, and <code>ports</code> the list of their names. Only the lines that read the file change.",
        note="<p><code>with open(...) as f:</code> opens the file, runs the indented lines, then closes the file for you, even if one of them crashes.</p>",
        example='with open("vlans.txt") as f:\n    vlans = f.read()\n# the file is closed here, and vlans still holds its text',
        hints=["The first line becomes: with open(\"status.txt\") as f:", "Indent text = f.read() under it and delete f.close()."],
        when_to_use="Use with open every time. You'll meet open and close in older scripts, where a crash in between leaves the file open.",
        uses=["a with block"],
        before=[('with open("status.txt") as f:\n    text = f.read()', 'f = open("status.txt")\ntext = f.read()\nf.close()')],
    ),
    _card(
        "rw-dist-quiz-isdigit", "dist-quiz-code",
        ask="Test the VLAN with <code>.isdigit()</code> before converting it, instead of using <code>try</code> / <code>except</code>.",
        goal="<code>vlan_counts(text)</code> should still return <code>{10: 2, 20: 1}</code>: ports per VLAN number, skipping blank lines and VLANs that aren't numbers.",
        note="<p><code>s.isdigit()</code> is True when the text <code>s</code> is made only of digits, so <code>int(s)</code> is safe. <code>continue</code> skips to the next turn of the loop.</p>",
        example='"9214".isdigit()   # True\n"auto".isdigit()   # False',
        hints=["Before converting, skip bad values: if not vlan.isdigit(): and continue on the next line.", "After that, v = int(vlan) can't fail, so try and except can go."],
        when_to_use="Use .isdigit() for plain whole numbers like VLAN IDs. Use try / except when values can be negative or have decimals, which .isdigit() turns away.",
        uses=[".isdigit()"], avoids=["try / except"],
        after=[("        try:\n            v = int(vlan)\n        except ValueError:\n            continue", "        if not vlan.isdigit():\n            continue\n        v = int(vlan)")],
    ),
    # ---------------------------------------------------------------- core
    _card(
        "rw-core-l02-comp", "core-l02-code",
        ask="Replace the <code>for</code> loop with a list comprehension that has an <code>if</code>.",
        goal="<code>missing</code> should still be the settings from <code>required</code> whose text isn't in <code>config</code>: <code>[\"logging host\", \"snmp-server\"]</code>.",
        note=LIST_COMP + "<p><code>a not in b</code> is True when the text <code>a</code> doesn't appear anywhere in <code>b</code>.</p>",
        example='allowed = "10 20 30"\nextra = [v for v in ["10", "99"] if v not in allowed]\n# extra is ["99"]',
        hints=["You keep the item itself, so the front part is just req.", "The rest: for req in required if req not in config"],
        when_to_use=WHEN_COMP,
        uses=["a list comprehension"], avoids=["a for loop"],
        after=[("missing = []\nfor req in required:\n    if req not in config:\n        missing.append(req)", "missing = [req for req in required if req not in config]")],
    ),
    _card(
        "rw-core-l06-comp", "core-l06-code",
        ask="Replace the <code>for</code> loop with a list comprehension that has an <code>if</code>.",
        goal="<code>down</code> should still be the names of the interfaces whose status is down: <code>[\"Ethernet2\", \"Ethernet3\"]</code>. <code>eth1_mtu</code> stays as it is.",
        note=LIST_COMP + "<p><code>for key, value in d.items()</code> works inside a comprehension too.</p>",
        example='peers = {"10.0.0.1": {"asn": 65001}, "10.0.0.2": {"asn": 65002}}\nfar = [ip for ip, info in peers.items() if info["asn"] == 65002]\n# far is ["10.0.0.2"]',
        hints=["The loop part is the same as before: for name, info in data[\"interfaces\"].items()", "Put name in front of it, and if info[\"status\"] == \"down\" after it."],
        when_to_use=WHEN_COMP,
        uses=["a list comprehension"], avoids=["a for loop"],
        after=[('down = []\nfor name, info in data["interfaces"].items():\n    if info["status"] == "down":\n        down.append(name)', 'down = [name for name, info in data["interfaces"].items() if info["status"] == "down"]')],
    ),
    _card(
        "rw-core-l07-comp", "core-l07-code",
        ask="Replace the <code>for</code> loop with a dict comprehension. Keep the <code>try</code> / <code>except</code>.",
        goal="<code>sites(text)</code> should still return hostname to site, with <code>\"unknown\"</code> for a device that has no site, and <code>None</code> when the text isn't valid JSON.",
        note=DICT_COMP,
        example='ports = [{"name": "Et1", "mtu": 9214}, {"name": "Et2"}]\nmtus = {p["name"]: p.get("mtu", 1500) for p in ports}\n# mtus is {"Et1": 9214, "Et2": 1500}',
        hints=["The key is dev[\"hostname\"] and the value is dev.get(\"site\", \"unknown\").", "You can return it straight away: return {key: value for dev in data}"],
        when_to_use=WHEN_COMP,
        uses=["a dict comprehension"], avoids=["a for loop"],
        after=[('    results = {}\n    for dev in data:\n        results[dev["hostname"]] = dev.get("site", "unknown")\n    return results', '    return {dev["hostname"]: dev.get("site", "unknown") for dev in data}')],
    ),
    _card(
        "rw-core-quiz-comp", "core-quiz-code",
        ask="Replace the <code>for</code> loop with a list comprehension that has an <code>if</code>. Keep the <code>try</code> / <code>except</code>.",
        goal="<code>down_peers(text)</code> should still return the IPs of peers whose <code>peerState</code> isn't <code>Established</code>, here <code>[\"10.0.0.2\"]</code>, and <code>None</code> when the text isn't valid JSON.",
        note=LIST_COMP + "<p><code>for key, value in d.items()</code> works inside a comprehension too.</p>",
        example='mtus = {"Et1": {"mtu": 9214}, "Et2": {"mtu": 1500}}\nwrong = [name for name, info in mtus.items() if info["mtu"] != 9214]\n# wrong is ["Et2"]',
        hints=["The loop part is the same as before, ending in [\"peers\"].items()", "Put ip in front of it, and if info[\"peerState\"] != \"Established\" after it."],
        when_to_use=WHEN_COMP,
        uses=["a list comprehension"], avoids=["a for loop"],
        after=[('    out = []\n    for ip, info in data["vrfs"]["default"]["peers"].items():\n        if info["peerState"] != "Established":\n            out.append(ip)\n    return out', '    return [\n        ip for ip, info in data["vrfs"]["default"]["peers"].items()\n        if info["peerState"] != "Established"\n    ]')],
    ),
]
