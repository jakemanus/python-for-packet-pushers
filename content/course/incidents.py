"""Daily incident tickets: one short parsing puzzle a day, in turn, worth bonus XP.

Solvable with the Access unit alone. Everything else a ticket needs (what each
column means, which values are text or numbers, any new Python) is in its prompt.
Ids are permanent. Add new tickets at the end.
"""
from pfpp.schema import Lab

TEXT_NOTE = "Everything you split out of a line is text, so turn it into a number with <code>int()</code> before you compare or add."


def ticket(id, title, story, task, file, text, columns, start, body, show, checks, hints, notes=()):
    """`start` creates the answer variables, `body` is the reference loop, `show` prints the answer."""
    head = f'# text is the whole file as one string\ntext = open("{file}").read()\n\n{start}\n'
    prompt = (
        f"<p>{story}</p><p><b>Your job:</b> {task}</p>"
        f"<p><b>The file:</b> {columns}</p>"
        + ("<p><b>Good to know:</b></p><ul>" + "".join(f"<li>{n}</li>" for n in notes) + "</ul>" if notes else "")
    )
    return Lab(
        id=id, title=title, prompt=prompt, files={file: text},
        starter=f"{head}\n# your loop here\n\nprint({show})\n",
        solution=f"{head}\n{body}\nprint({show})\n",
        checks=checks, hints=hints,
    )


INCIDENTS = [
    ticket(
        id="inc-errdisabled",
        title="Ports shut down after a power cut",
        story="Power came back in the closet and some ports on access1 put themselves into <code>errdisabled</code>. The field tech needs the list.",
        task="build the list <code>ports</code> with the name of every port whose status is <code>errdisabled</code>, in file order. "
             "For one such port, Et9, the answer would be <code>[\"Et9\"]</code>.",
        file="status.txt",
        text="""Port  Name      Status       Vlan
Et1   printer1  connected    10
Et2   desk-14   errdisabled  10
Et3   desk-15   notconnect   10
Et4   camera2   errdisabled  30
Et5   ap-lobby  connected    20
Et6   desk-16   errdisabled  10
""",
        columns="the first line is a header. Every other line has four words: port, name, status, VLAN.",
        start="ports = []",
        body="""for line in text.splitlines():
    parts = line.split()
    if parts[2] == "errdisabled":
        ports.append(parts[0])
""",
        show="ports",
        checks='check("ports", ports, ["Et2", "Et4", "Et6"])\n',
        hints=[
            "Loop over text.splitlines() and split each line into parts.",
            "The status is the third word, so it is parts[2]. The port is parts[0].",
            'if parts[2] == "errdisabled": then, indented under it, ports.append(parts[0])',
        ],
    ),
    ticket(
        id="inc-crc",
        title="Slow file copies: find the bad cable",
        story="Users say file copies crawl. A damaged cable shows up as a high count of FCS errors (frames that arrived corrupted).",
        task="build the list <code>bad_ports</code> with every port that has <b>more than 100</b> FCS errors, in file order.",
        file="errors.txt",
        text="""Port FCS Runts Giants
Et1 0 0 0
Et2 4312 12 0
Et3 100 250 0
Et4 7 0 900
Et5 101 0 0
""",
        columns="the first line is a header. Every other line has four words: port, FCS errors, runts, giants. Only the FCS count matters here.",
        start="bad_ports = []",
        body="""for line in text.splitlines():
    if line.startswith("Port"):
        continue
    parts = line.split()
    if int(parts[1]) > 100:
        bad_ports.append(parts[0])
""",
        show="bad_ports",
        checks='check("bad_ports", bad_ports, ["Et2", "Et5"])\n',
        hints=[
            "The header has the word FCS where the count should be, and int() crashes on it. Skip that line first.",
            'if line.startswith("Port"): continue',
            "Then compare the second word as a number: if int(parts[1]) > 100:",
        ],
        notes=[TEXT_NOTE, "<code>continue</code> inside a loop skips the rest of this turn and goes to the next line."],
    ),
    ticket(
        id="inc-bgp-down",
        title="BGP alarm: which neighbors dropped?",
        story="Monitoring says border1 lost some BGP sessions. A healthy session shows the state <code>Estab</code>. Any other state means it is down.",
        task="build the list <code>down</code> with the IP address of every neighbor whose state is <b>not</b> <code>Estab</code>, in file order.",
        file="bgp.txt",
        text="""Neighbor AS State
10.1.1.0 65100 Estab
10.1.1.2 65100 Active
10.1.1.4 65101 Estab
10.1.1.6 65102 Idle
10.1.1.8 65102 Connect
""",
        columns="the first line is a header. Every other line has three words: neighbor IP, AS number, state.",
        start="down = []",
        body="""for line in text.splitlines():
    if line.startswith("Neighbor"):
        continue
    parts = line.split()
    if parts[2] != "Estab":
        down.append(parts[0])
""",
        show="down",
        checks='check("down", down, ["10.1.1.2", "10.1.1.6", "10.1.1.8"])\n',
        hints=[
            "The header's third word is State, which is also not Estab, so skip the header or it ends up in your list.",
            'if line.startswith("Neighbor"): continue',
            'if parts[2] != "Estab": then, indented under it, down.append(parts[0])',
        ],
        notes=["<code>!=</code> means not equal.", "<code>continue</code> inside a loop skips the rest of this turn and goes to the next line."],
    ),
    ticket(
        id="inc-logins",
        title="Someone is guessing passwords",
        story="The security team sees failed logins on core1 and wants the source addresses to block.",
        task="build the list <code>sources</code> with the IP address from every line that contains <code>Login failed</code>. "
             "List each address <b>once</b>, in the order it first appears.",
        file="auth.log",
        text="""09:14:02 core1 Login failed for admin from 203.0.113.7
09:14:05 core1 Login failed for root from 203.0.113.7
09:14:09 core1 Login ok for maria from 10.0.0.21
09:15:40 core1 Login failed for admin from 198.51.100.30
09:15:44 core1 Login failed for test from 203.0.113.7
09:16:10 core1 Login failed for cisco from 192.0.2.99
""",
        columns="no header. The IP address is always the last word of the line.",
        start="sources = []",
        body="""for line in text.splitlines():
    if "Login failed" in line:
        ip = line.split()[-1]
        if ip not in sources:
            sources.append(ip)
""",
        show="sources",
        checks='check("sources", sources, ["203.0.113.7", "198.51.100.30", "192.0.2.99"])\n',
        hints=[
            'Keep only the failed lines: if "Login failed" in line:',
            "The last word of a line is line.split()[-1]. Save it as ip.",
            "Before you append, test: if ip not in sources:",
        ],
        notes=["<code>x not in my_list</code> is True when the list doesn't hold x yet."],
    ),
    ticket(
        id="inc-flap",
        title="Is Ethernet7 flapping?",
        story="A server owner says their link on <code>Ethernet7</code> keeps bouncing. Count the drops so you can prove it.",
        task="set <code>drops</code> to the number of times <code>Ethernet7</code> went <code>down</code>. It should be a number, like <code>5</code>.",
        file="links.log",
        text="""10:01:12 Ethernet7 down
10:01:15 Ethernet7 up
10:02:40 Ethernet70 down
10:02:41 Ethernet7 down
10:02:44 Ethernet7 up
10:03:30 Ethernet12 down
10:04:01 Ethernet70 up
10:04:09 Ethernet7 down
""",
        columns="no header. Every line has three words: time, port, new state. <code>Ethernet70</code> is a different port, so don't count it.",
        start="drops = 0",
        body="""for line in text.splitlines():
    parts = line.split()
    if parts[1] == "Ethernet7" and parts[2] == "down":
        drops = drops + 1
""",
        show="drops",
        checks='check("drops", drops, 3)\n',
        hints=[
            '"Ethernet7" in line is also True for Ethernet70. Compare the second word with == instead.',
            'Two tests in one if: parts[1] == "Ethernet7" and parts[2] == "down"',
            "Inside the if, add one: drops = drops + 1",
        ],
    ),
    ticket(
        id="inc-mtu",
        title="Storage traffic stalls: wrong MTU",
        story="Storage traffic uses jumbo frames, so every port on leaf4 should have <code>mtu 9214</code>. Someone missed a few.",
        task="build the list <code>wrong</code> with the name of every interface whose <code>mtu</code> line is <b>not</b> 9214, in file order. "
             "Use names as they appear, like <code>\"Ethernet9\"</code>.",
        file="leaf4.cfg",
        text="""interface Ethernet1
   mtu 9214
interface Ethernet2
   mtu 1500
interface Ethernet3
   mtu 9214
interface Ethernet4
   mtu 9000
""",
        columns="a running config. Each <code>interface</code> line is followed by one indented <code>mtu</code> line that belongs to it.",
        start='wrong = []\nname = ""   # the interface you are inside right now',
        body="""for line in text.splitlines():
    parts = line.split()
    if parts[0] == "interface":
        name = parts[1]
    elif parts[1] != "9214":
        wrong.append(name)
""",
        show="wrong",
        checks='check("wrong", wrong, ["Ethernet2", "Ethernet4"])\n',
        hints=[
            "Split each line. The first word is either interface or mtu.",
            "On an interface line, only remember the name: name = parts[1]",
            'On an mtu line (use else or elif), test parts[1] != "9214" and append name.',
        ],
        notes=[
            "The name and the MTU are on different lines. Save the name in a variable when you see it. "
            "It is still there on the next turn of the loop.",
        ],
    ),
    ticket(
        id="inc-power",
        title="Switch lost a power supply",
        story="A chassis raised a power alarm. The vendor wants the failed slots, and you want to know how much power is left.",
        task="build the list <code>failed</code> with the slot of every supply whose status is <code>Failed</code> (as text, like <code>\"9\"</code>), "
             "and set <code>watts_left</code> to the total watts of the supplies whose status is <code>Ok</code> (as a number).",
        file="power.txt",
        text="""Slot Model Watts Status
1 PWR-3K 3000 Ok
2 PWR-3K 3000 Failed
3 PWR-2K 2700 Ok
4 PWR-2K 2700 Failed
""",
        columns="the first line is a header. Every other line has four words: slot, model, watts, status. The status is always <code>Ok</code> or <code>Failed</code>.",
        start="failed = []\nwatts_left = 0",
        body="""for line in text.splitlines():
    parts = line.split()
    if parts[3] == "Failed":
        failed.append(parts[0])
    elif parts[3] == "Ok":
        watts_left = watts_left + int(parts[2])
""",
        show="failed, watts_left",
        checks='check("failed", failed, ["2", "4"])\ncheck("watts_left", watts_left, 5700)\n',
        hints=[
            "Use if for Failed and elif for Ok. The header matches neither, so it is skipped for free.",
            "For a failed supply: failed.append(parts[0])",
            "For a good one: watts_left = watts_left + int(parts[2])",
        ],
        notes=[TEXT_NOTE],
    ),
    ticket(
        id="inc-temp",
        title="Data center is running hot",
        story="The cooling failed for an hour. Find the sensors that went over their limit.",
        task="build the list <code>hot</code> with the name of every sensor whose temperature is <b>higher than</b> its own limit, in file order. "
             "A sensor exactly at its limit is fine.",
        file="temps.csv",
        text="""inlet,31,40
cpu,96,95
asic,105,105
psu1,71,65
psu2,9,65
""",
        columns="no header. Every line has three values with commas between them and no spaces: sensor name, temperature now, limit. Both are whole numbers in Celsius.",
        start="hot = []",
        body="""for line in text.splitlines():
    name, temp, limit = line.split(",")
    if int(temp) > int(limit):
        hot.append(name)
""",
        show="hot",
        checks='check("hot", hot, ["cpu", "psu1"])\n',
        hints=[
            'Split on commas: line.split(",")',
            'As text, "9" is bigger than "65", because it compares the first character. Convert both sides with int().',
            "if int(temp) > int(limit): then, indented under it, hot.append(name)",
        ],
        notes=[
            TEXT_NOTE,
            "When you know there are three values, you can name them all at once: <code>a, b, c = \"x,1,2\".split(\",\")</code>.",
        ],
    ),
    ticket(
        id="inc-ping",
        title="Site outage: dead or just lossy?",
        story="A site is having trouble. You pinged every device 5 times and now need to know which are fully dead and which only lose some packets.",
        task="build two lists of device names, in file order. <code>dead</code>: devices that answered 0 pings. "
             "<code>lossy</code>: devices that answered at least 1 but fewer than 5. Devices that answered all 5 go in neither.",
        file="ping.csv",
        text="""rtr1,5
sw1,0
sw2,3
ap1,5
ap2,0
cam1,4
""",
        columns="no header. Every line has two values with a comma between them and no spaces: device name, pings answered (0 to 5).",
        start="dead = []\nlossy = []",
        body="""for line in text.splitlines():
    name, answered = line.split(",")
    if int(answered) == 0:
        dead.append(name)
    elif int(answered) < 5:
        lossy.append(name)
""",
        show="dead, lossy",
        checks='check("dead", dead, ["sw1", "ap2"])\ncheck("lossy", lossy, ["sw2", "cam1"])\n',
        hints=[
            'Split on the comma: name, answered = line.split(",")',
            "Test for 0 first: if int(answered) == 0:",
            "Then use elif with less than 5. It only runs when the first test was False, so 0 can't end up in both lists.",
        ],
        notes=[TEXT_NOTE],
    ),
    ticket(
        id="inc-ntp",
        title="Log times don't match",
        story="Logs from different switches show different times, so some clocks have lost their time server (NTP).",
        task="build the list <code>drifting</code> with the name of every device whose clock is <code>unsynchronised</code>, in file order.",
        file="ntp.txt",
        text="""leaf1: clock is synchronised to 10.0.0.50
leaf2: clock is unsynchronised
leaf3: clock is synchronised to 10.0.0.51
spine1: clock is unsynchronised
""",
        columns="no header. Every line starts with the device name and a colon, like <code>leaf1:</code>. "
                "Leave the colon out of your list: <code>\"leaf1\"</code>, not <code>\"leaf1:\"</code>.",
        start="drifting = []",
        body="""for line in text.splitlines():
    if "unsynchronised" in line:
        drifting.append(line.split(":")[0])
""",
        show="drifting",
        checks='check("drifting", drifting, ["leaf2", "spine1"])\n',
        hints=[
            'Test for the bad word: if "unsynchronised" in line:',
            'Splitting on the colon leaves the name on its own: line.split(":")',
            'The name is the first piece: line.split(":")[0]',
        ],
        notes=[
            "<code>\"synchronised\" in line</code> is True on every line here, because <code>unsynchronised</code> contains that word too.",
            "<code>.split(\":\")</code> chops wherever there is a colon, and drops the colon.",
        ],
    ),
    ticket(
        id="inc-upgrade",
        title="Security advisory: who needs the upgrade?",
        story="A security advisory says every switch must run version <code>4.30.5M</code>. Your change request needs one line per switch that doesn't.",
        task="build the list <code>todo</code> with one string per switch that is <b>not</b> on <code>4.30.5M</code>, in file order, written as "
             "<code>name: version</code>. A switch called sw9 on 4.20.1F would give <code>\"sw9: 4.20.1F\"</code>.",
        file="versions.csv",
        text="""leaf1,7050X3,4.30.5M
leaf2,7050X3,4.28.3M
leaf3,7280R3,4.30.5M
leaf4,7280R3,4.29.1F
spine1,7800R3,4.28.3M
""",
        columns="no header. Every line has three values with commas between them and no spaces: switch name, model, version.",
        start="todo = []",
        body="""for line in text.splitlines():
    name, model, version = line.split(",")
    if version != "4.30.5M":
        todo.append(f"{name}: {version}")
""",
        show="todo",
        checks='check("todo", todo, ["leaf2: 4.28.3M", "leaf4: 4.29.1F", "spine1: 4.28.3M"])\n',
        hints=[
            'Split on commas: name, model, version = line.split(",")',
            'Versions are text, so compare them as text: if version != "4.30.5M":',
            'Build the string with an f-string: f"{name}: {version}"',
        ],
    ),
    ticket(
        id="inc-acl",
        title="How much is the firewall rule blocking?",
        story="An app team says an access list is blocking them. Add up how many packets its deny rules have dropped.",
        task="set <code>blocked</code> to the total number of packets matched by all the <code>deny</code> rules, as a number.",
        file="acl.txt",
        text="""10 permit tcp 10.0.0.0/8 1200
20 deny tcp 192.0.2.0/24 45
30 permit udp 10.0.0.0/8 310
40 deny udp any 5
50 deny ip any 150
""",
        columns="no header. Every line has five words: rule number, action (<code>permit</code> or <code>deny</code>), protocol, source, packets matched.",
        start="blocked = 0",
        body="""for line in text.splitlines():
    parts = line.split()
    if parts[1] == "deny":
        blocked = blocked + int(parts[-1])
""",
        show="blocked",
        checks='check("blocked", blocked, 200)\n',
        hints=[
            'The action is the second word: if parts[1] == "deny":',
            "The packet count is the last word: parts[-1]",
            "Add it to the total as a number: blocked = blocked + int(parts[-1])",
        ],
        notes=[TEXT_NOTE],
    ),
    ticket(
        id="inc-mac",
        title="Find the rogue laptop",
        story="Security wants an unknown laptop unplugged. They gave you its MAC address, and you need the port it is on.",
        task="set <code>port</code> to the port where the MAC address in <code>wanted</code> was learned, as text like <code>\"Et9\"</code>.",
        file="mac.txt",
        text="""10 00:1c:73:aa:00:01 Et1
10 00:1C:73:AA:00:02 Et4
20 00:1C:73:BB:00:21 Et7
20 00:1c:73:bb:00:22 Et9
""",
        columns="no header. Every line has three words: VLAN, MAC address, port. Some MAC addresses are in capital letters and some are not. They mean the same thing.",
        start='wanted = "00:1c:73:bb:00:21"\nport = None   # replace this when you find it',
        body="""for line in text.splitlines():
    parts = line.split()
    if parts[1].lower() == wanted:
        port = parts[2]
""",
        show="port",
        checks='check("port", port, "Et7")\n',
        hints=[
            "The MAC is the second word: parts[1]",
            "wanted is all lowercase, so lowercase the one from the file before comparing: parts[1].lower()",
            "if parts[1].lower() == wanted: then, indented under it, port = parts[2]",
        ],
        notes=[
            "<code>==</code> cares about capitals: <code>\"AA\" == \"aa\"</code> is False. <code>\"AA\".lower()</code> gives <code>\"aa\"</code>.",
        ],
    ),
    ticket(
        id="inc-links",
        title="Video calls break up: find the full links",
        story="Video calls break up at 2 PM every day. You suspect a WAN link that is nearly full at that time.",
        task="build the list <code>full</code> with the name of every link that is using <b>80 percent or more</b> of its speed, in file order.",
        file="links.csv",
        text="""wan1,850,1000
wan2,90,1000
wan3,80,100
wan4,790,1000
wan5,99,100
""",
        columns="no header. Every line has three values with commas between them and no spaces: link name, traffic now, link speed. Both are whole numbers in Mbps.",
        start="full = []",
        body="""for line in text.splitlines():
    name, used, speed = line.split(",")
    percent = int(used) * 100 / int(speed)
    if percent >= 80:
        full.append(name)
""",
        show="full",
        checks='check("full", full, ["wan1", "wan3", "wan5"])\n',
        hints=[
            'Split on commas: name, used, speed = line.split(",")',
            "Work out the percent with numbers: percent = int(used) * 100 / int(speed)",
            "if percent >= 80: then, indented under it, full.append(name)",
        ],
        notes=[
            TEXT_NOTE,
            "Percent used is <code>used * 100 / speed</code>. In Python <code>*</code> multiplies and <code>/</code> divides.",
            "<code>&gt;=</code> means greater than or equal to, so 80 itself counts.",
        ],
    ),
]
