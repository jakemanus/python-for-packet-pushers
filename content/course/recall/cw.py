"""Level 5 drills: everyday network automation tasks beyond the core recipe.

They cover text/log/config processing, checking configs against requirements, incomplete or
malformed input, exception handling with understandable failures, and debugging short scripts.
JSON and Jinja2 are extras: common in network automation and cheap to learn.

Task fields used by recall.py:
  starter  - code the learner starts from (debug drills give broken code); default is a blank solve()
  extra    - more inputs to test (edge cases); the expected answer comes from running the solution
  show_want - print the expected output in the file header (for the Jinja drill)
"""

CW = [
    # ------------------------------------------------------------- JSON
    dict(
        name="JSON: interfaces that aren't connected (eAPI style)",
        ask="text is JSON like Arista eAPI's 'show interfaces status | json'. Return a sorted list of interface names whose linkStatus is not connected.",
        text="""{"interfaceStatuses": {
  "Ethernet1": {"description": "spine1", "linkStatus": "connected", "vlanInformation": {"vlanId": 10}},
  "Ethernet2": {"description": "", "linkStatus": "notconnect", "vlanInformation": {"vlanId": 10}},
  "Ethernet3": {"description": "server-a", "linkStatus": "errdisabled", "vlanInformation": {"vlanId": 20}},
  "Ethernet4": {"description": "server-b", "linkStatus": "connected", "vlanInformation": {"vlanId": 20}}
}}
""",
        hints=[
            "JSON is just text that looks like Python dicts and lists. json.loads(text) turns it into real dicts and lists. "
            "Put  import json  at the top of the file.  data = json.loads(text)",
            "No splitting, no skipping headers: the structure is already there. data[\"interfaceStatuses\"] is a dict: interface name -> details.",
            "Loop over a dict's pairs with .items():\n    for name, info in data[\"interfaceStatuses\"].items():\n"
            "Then info[\"linkStatus\"] is that interface's status.",
            "Step 5 code:\n        if info[\"linkStatus\"] != \"connected\":\n            results.append(name)\n    then  return sorted(results)",
        ],
        solution='''import json


def solve(text):
    data = json.loads(text)
    results = []
    for name, info in data["interfaceStatuses"].items():
        if info["linkStatus"] != "connected":
            results.append(name)
    return sorted(results)
'''),
    dict(
        name="JSON: BGP peers that aren't Established (nested)",
        ask="text is JSON like 'show ip bgp summary | json'. Return a dict of peer IP -> peerState for every peer that is not Established.",
        text="""{"vrfs": {"default": {"routerId": "10.0.0.11", "peers": {
  "10.0.0.1": {"peerState": "Established", "asn": "65001", "prefixReceived": 120},
  "10.0.0.2": {"peerState": "Active", "asn": "65001", "prefixReceived": 0},
  "10.0.0.3": {"peerState": "Idle", "asn": "65002", "prefixReceived": 0}
}}}}
""",
        hints=[
            "import json, then data = json.loads(text). The peers are nested three deep: data[\"vrfs\"][\"default\"][\"peers\"]. "
            "Read the brackets one at a time like a path: vrfs -> default -> peers.",
            "Tip: save the deep part in a short name first:  peers = data[\"vrfs\"][\"default\"][\"peers\"]",
            "for ip, info in peers.items():  then info[\"peerState\"] is the state.",
            "Step 5 code (results starts as {}):\n        if info[\"peerState\"] != \"Established\":\n            results[ip] = info[\"peerState\"]",
        ],
        solution='''import json


def solve(text):
    data = json.loads(text)
    peers = data["vrfs"]["default"]["peers"]
    results = {}
    for ip, info in peers.items():
        if info["peerState"] != "Established":
            results[ip] = info["peerState"]
    return results
'''),
    dict(
        name="JSON: leafs on the wrong software version",
        ask="text is a JSON list of devices. Return a list of hostnames of leaf switches NOT on version 4.32.2F. A device with no version listed counts as not compliant.",
        text="""[
  {"hostname": "leaf1", "role": "leaf", "version": "4.32.2F"},
  {"hostname": "leaf2", "role": "leaf", "version": "4.30.1F"},
  {"hostname": "spine1", "role": "spine", "version": "4.30.1F"},
  {"hostname": "leaf3", "role": "leaf"}
]
""",
        hints=[
            "This JSON starts with [ so json.loads gives you a LIST of dicts, one per device. Loop over it directly:\n    for dev in data:",
            "leaf3 has no \"version\" key, so dev[\"version\"] would crash with KeyError. dev.get(\"version\") gives None instead of crashing.",
            "Two conditions: it's a leaf AND its version isn't the target. None != \"4.32.2F\" is True, so the missing one is caught automatically.",
            "Step 5 code:\n        if dev[\"role\"] == \"leaf\" and dev.get(\"version\") != \"4.32.2F\":\n            results.append(dev[\"hostname\"])",
        ],
        solution='''import json


def solve(text):
    data = json.loads(text)
    results = []
    for dev in data:
        if dev["role"] == "leaf" and dev.get("version") != "4.32.2F":
            results.append(dev["hostname"])
    return results
'''),
    dict(
        name="JSON: survive broken input",
        ask="text should be JSON holding a list of devices under the key devices. Return a list of hostnames whose role is spine. If text isn't valid JSON, print a clear message and return None. A device with no role is skipped. (The checker also feeds you broken input.)",
        text="""{"devices": [
  {"hostname": "leaf1", "role": "leaf"},
  {"hostname": "spine1", "role": "spine"},
  {"hostname": "spine2", "role": "spine"},
  {"hostname": "oob1"}
]}
""",
        extra=['{"devices": [', '{"devices": [{"hostname": "x"}]}'],
        hints=[
            "Bad JSON makes json.loads raise json.JSONDecodeError. Catch it with try/except, just like int() and ValueError in the file-reading lesson.",
            "    try:\n        data = json.loads(text)\n    except json.JSONDecodeError as e:\n"
            "        print(\"Could not read the inventory JSON:\", e)\n        return None",
            "Then loop over data[\"devices\"]. oob1 has no role, so use dev.get(\"role\") instead of dev[\"role\"].",
            "Step 5 code:\n        if dev.get(\"role\") == \"spine\":\n            results.append(dev[\"hostname\"])",
            "Why this way: printing what went wrong and returning None lets the caller decide what to do, instead of crashing with a traceback.",
        ],
        solution='''import json


def solve(text):
    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        print("Could not read the inventory JSON:", e)
        return None
    results = []
    for dev in data["devices"]:
        if dev.get("role") == "spine":
            results.append(dev["hostname"])
    return results
'''),
    # ------------------------------------------------------------- config validation
    dict(
        name="config: required settings that are missing",
        ask="Every switch must have these settings: ntp server, logging host, aaa authentication, snmp-server, spanning-tree mode. Return a list of the ones missing from this config, in that order.",
        text="""hostname leaf1
ntp server 10.0.0.50
logging host 10.0.0.60
!
interface Ethernet1
   description uplink
!
aaa authentication login default group tacacs+ local
""",
        hints=[
            "Start with the requirements as a list inside your function:\n"
            "    required = [\"ntp server\", \"logging host\", \"aaa authentication\", \"snmp-server\", \"spanning-tree mode\"]",
            "Simple first version: loop over the requirements (not the lines) and check each one against the whole config with  in.",
            "Step 5 code:\n    for req in required:\n        if req not in text:\n            results.append(req)",
            "Know the limit: req in text would also match a comment like '! ntp server' or 'no ntp server'. "
            "A stricter version checks that some line actually starts with it. Get the simple version working first, then improve it.",
        ],
        solution='''def solve(text):
    required = ["ntp server", "logging host", "aaa authentication", "snmp-server", "spanning-tree mode"]
    results = []
    for req in required:
        if req not in text:
            results.append(req)
    return results
'''),
    dict(
        name="config: Ethernet ports without MTU 9214",
        ask="Every Ethernet interface needs 'mtu 9214'. Return a dict of interface -> what it has instead: the MTU it found, or \"missing\". Ignore non-Ethernet interfaces.",
        text="""interface Ethernet1
   mtu 9214
!
interface Ethernet2
   mtu 1500
!
interface Ethernet3
   description no mtu here
!
interface Loopback0
   ip address 10.0.0.1/32
!
""",
        hints=[
            "Same 'which interface am I under?' trick as the config audit twist:  current = None  before the loop, "
            "and set it when a line starts with 'interface '.",
            "Keep a dict of what each Ethernet interface has. When you hit its interface line, assume the worst:  mtus[current] = \"missing\"",
            "When line.strip() starts with 'mtu ' and you're under an Ethernet interface, overwrite it:  mtus[current] = line.split()[1]",
            "After the loop, keep the ones that aren't \"9214\":\n    for name, mtu in mtus.items():\n        if mtu != \"9214\":\n            results[name] = mtu",
        ],
        solution='''def solve(text):
    mtus = {}
    current = None
    for line in text.splitlines():
        if line.startswith("interface "):
            current = line.split()[1]
            if current.startswith("Ethernet"):
                mtus[current] = "missing"
        elif line.strip().startswith("mtu ") and current in mtus:
            mtus[current] = line.split()[1]
    results = {}
    for name, mtu in mtus.items():
        if mtu != "9214":
            results[name] = mtu
    return results
'''),
    # ------------------------------------------------------------- malformed input
    dict(
        name="bad input: report lines you can't read",
        ask="Return {\"mismatch\": [...], \"malformed\": [...]}, two lists of port names: ports whose MTU isn't 9214, and ports whose line is broken (MTU missing or not a number). Don't crash.",
        text="""Port    MTU     Status
Et1     9214    up
Et2     1500    up
Et3     jumbo   up
Et4

Et5     9214    up
""",
        hints=[
            "Start with the answer shape:  results = {\"mismatch\": [], \"malformed\": []}  . Then the normal loop, skip blanks and the 'Port' header, split.",
            "Broken line 1, Et4: it has only one field. Check  if len(parts) < 2:  , append parts[0] to results[\"malformed\"], then continue.",
            "Broken line 2, Et3: int(\"jumbo\") raises ValueError. Wrap it:\n"
            "        try:\n            mtu = int(parts[1])\n        except ValueError:\n            results[\"malformed\"].append(parts[0])\n            continue",
            "Then the normal check:\n        if mtu != 9214:\n            results[\"mismatch\"].append(parts[0])",
            "Why this way: one bad row shouldn't stop the whole report. Collecting it shows the operator what to fix.",
        ],
        solution='''def solve(text):
    results = {"mismatch": [], "malformed": []}
    for line in text.splitlines():
        if not line.strip() or line.startswith("Port"):
            continue
        parts = line.split()
        if len(parts) < 2:
            results["malformed"].append(parts[0])
            continue
        try:
            mtu = int(parts[1])
        except ValueError:
            results["malformed"].append(parts[0])
            continue
        if mtu != 9214:
            results["mismatch"].append(parts[0])
    return results
'''),
    # ------------------------------------------------------------- debugging
    dict(
        name="debug: flap counter with 4 bugs",
        ask="This script should return a dict counting how many times each port went down, like {'Et5': 2}. DOWN in capitals counts too, and the header line should be skipped. It has 4 bugs. Don't rewrite it: run it, read the result, fix one bug at a time.",
        text="""# time   device  port  event
10:01    leaf1   Et5   down
10:02    leaf1   Et5   up
10:03    leaf1   Et9   DOWN

10:04    leaf1   Et5   down
""",
        starter='''def solve(text):
    counts = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        parts = line.split()
        if parts[3] == "down":
            counts[parts[1]] = counts.get(parts[1], 0) + 1
        return counts
''',
        hints=[
            "Debug move 1: add  print(parts)  as the first line inside the loop and run. How many lines get printed? Why so few?",
            "Bug 1: return counts is indented inside the loop, so the function quits after the first line. Un-indent it to line up with for.",
            "Bug 2: the header line isn't skipped. Add  or line.startswith(\"#\")  to the skip check.",
            "Bug 3: the key is parts[1], which is the device. The port is parts[2].",
            "Bug 4: 'DOWN' isn't 'down'. Compare  parts[3].lower() == \"down\"",
        ],
        solution='''def solve(text):
    counts = {}
    for line in text.splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        parts = line.split()
        if parts[3].lower() == "down":
            counts[parts[2]] = counts.get(parts[2], 0) + 1
    return counts
'''),
    dict(
        name="debug: up/down interfaces with 3 bugs",
        ask="Return the interfaces whose Status is up but whose Protocol is down (the classic 'cable is in but L2 is dead'). The script has 3 bugs. Fix them one at a time.",
        text="""Interface         IP Address      Status     Protocol
Ethernet1         10.1.1.1/31     up         up
Ethernet2         10.1.1.3/31     up         down
Loopback0         10.0.0.1/32     up         up

Ethernet3         unassigned      down       down
""",
        starter='''def solve(text):
    results = []
    for line in text.splitlines():
        if not text.strip() or text.startswith("Interface"):
            continue
        parts = line.split()
        if parts[2] == "up" or parts[3] == "down":
            results.append(parts[1])
    return results
''',
        hints=[
            "It returns [] with no error, which usually means the skip check throws everything away. Look at the skip line closely.",
            "Bug 1: text vs line. It checks the whole printout, which starts with 'Interface', so every line is skipped. Use line twice.",
            "Bug 2: up AND down, not up OR down. With or, any line that's up OR down matches.",
            "Bug 3: parts[1] is the IP address. The interface name is parts[0].",
        ],
        solution='''def solve(text):
    results = []
    for line in text.splitlines():
        if not line.strip() or line.startswith("Interface"):
            continue
        parts = line.split()
        if parts[2] == "up" and parts[3] == "down":
            results.append(parts[0])
    return results
'''),
    # ------------------------------------------------------------- Jinja2
    dict(
        name="Jinja2: write the config template",
        ask="solve() is already written: it loads the JSON and renders TEMPLATE. Your job is only to write TEMPLATE so the output matches WANTED OUTPUT exactly.",
        text="""[
  {"name": "Ethernet1", "desc": "spine1-uplink", "mtu": 9214},
  {"name": "Ethernet2", "desc": "spine2-uplink", "mtu": 9214}
]
""",
        show_want=True,
        starter='''import json
from jinja2 import Template

TEMPLATE = """"""   # write the template between the triple quotes


def solve(text):
    interfaces = json.loads(text)
    return Template(TEMPLATE).render(interfaces=interfaces)
''',
        hints=[
            "Jinja has two kinds of tags.  {{ something }}  prints a value.  {% for ... %} ... {% endfor %}  repeats a block.",
            "Inside the loop, each interface is a dict, and Jinja lets you write  i.name  for  i[\"name\"].  "
            "So the first line of each block is:  interface {{ i.name }}",
            "Newlines inside the triple quotes are copied into the output exactly, and so are the 3 spaces of indent before description and mtu.",
            "The whole template:\n"
            'TEMPLATE = """{% for i in interfaces %}interface {{ i.name }}\n'
            "   description {{ i.desc }}\n"
            "   mtu {{ i.mtu }}\n"
            '{% endfor %}"""',
        ],
        solution='''import json
from jinja2 import Template

TEMPLATE = """{% for i in interfaces %}interface {{ i.name }}
   description {{ i.desc }}
   mtu {{ i.mtu }}
{% endfor %}"""


def solve(text):
    interfaces = json.loads(text)
    return Template(TEMPLATE).render(interfaces=interfaces)
'''),
]
