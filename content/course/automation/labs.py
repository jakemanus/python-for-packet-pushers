"""Automation boss labs, ported from CoreWeave-Prep exercises.py (the 8 practice labs).

Each lab is a small real task with files. The text below is kept in the source's
format; LABS at the bottom turns it into Lab entries. Lab ids are permanent.
"""
from pfpp.schema import Lab

EXERCISES = []


def ex(**kw):
    EXERCISES.append(kw)

# ---------------------------------------------------------------- 1
ex(
    id="intstatus",
    title="Interface status: who needs attention?",
    skill="File and text processing",
    minutes=15,
    prompt="""<p><code>status.txt</code> holds <code>show interfaces status</code> output from an Arista leaf.
Write <code>parse_status(text)</code> that returns a list of dicts with keys <code>port</code>, <code>name</code>, <code>status</code> and <code>vlan</code>, one per interface.
Then write <code>needs_attention(rows)</code> that returns a list of the port names whose status is <code>notconnect</code> or <code>errdisabled</code>, in the order they appear.</p>
<p>All values are text with no spaces around them. A blank Name becomes an empty string <code>""</code>. Empty input gives an empty list.</p>
<p>Watch the blank descriptions on Et4 and Et7: what does <code>line.split()</code> do to those rows?</p>""",
    files={"status.txt": """Port       Name              Status       Vlan     Duplex Speed  Type
Et1        spine1-uplink     connected    routed   full   100G   100GBASE-SR4
Et2        spine2-uplink     connected    routed   full   100G   100GBASE-SR4
Et3        server-a          notconnect   10       auto   auto   10GBASE-T
Et4                          errdisabled  10       auto   auto   10GBASE-T
Et5        server-c          connected    20       full   10G    10GBASE-T
Et6        old-printer       disabled     1        auto   auto   10GBASE-T
Et7                          notconnect   10       auto   auto   10GBASE-T
"""},
    starter='''def parse_status(text):
    rows = []
    # your code here
    return rows


def needs_attention(rows):
    # your code here
    return []


text = open("status.txt").read()
rows = parse_status(text)
for r in rows:
    print(r)
print("needs attention:", needs_attention(rows))
''',
    tests='''rows = parse_status(open("status.txt").read())
check("7 interfaces parsed", len(rows), 7)
check("Et4 has empty name", rows[3]["name"] if len(rows) > 3 else None, "")
check("Et4 status read correctly", rows[3]["status"] if len(rows) > 3 else None, "errdisabled")
check("Et1 vlan", rows[0]["vlan"] if rows else None, "routed")
check("needs_attention", needs_attention(rows), ["Et3", "Et4", "Et7"])
check("empty input", parse_status(""), [])
''',
    hint="Use the header line: find where each column starts with <code>header.index(\"Status\")</code>, then slice every data line at those offsets and <code>.strip()</code> each piece.",
    solution='''def parse_status(text):
    lines = [l for l in text.splitlines() if l.strip()]
    if not lines:
        return []
    header = lines[0]
    cols = ["Port", "Name", "Status", "Vlan", "Duplex"]
    starts = [header.index(c) for c in cols]
    rows = []
    for line in lines[1:]:
        port = line[starts[0]:starts[1]].strip()
        name = line[starts[1]:starts[2]].strip()
        status = line[starts[2]:starts[3]].strip()
        vlan = line[starts[3]:starts[4]].strip()
        rows.append({"port": port, "name": name, "status": status, "vlan": vlan})
    return rows


def needs_attention(rows):
    bad = {"notconnect", "errdisabled"}
    return [r["port"] for r in rows if r["status"] in bad]
''',
)

# ---------------------------------------------------------------- 2
ex(
    id="bgp",
    title="BGP summary: find the sick peers",
    skill="Parsing device output",
    minutes=15,
    prompt="""<p><code>bgp.txt</code> is <code>show ip bgp summary</code> from a leaf. Write <code>parse_bgp(text)</code> returning a dict keyed by neighbor IP, each value a dict with <code>asn</code> (int), <code>state</code> (str) and <code>pfx</code> (int, or <code>None</code> when the session isn't established).</p>
<p>Then write <code>problems(peers)</code> returning a sorted list of strings:</p>
<ul><li><code>"10.1.1.4 AS65101 is Active"</code> for any peer not in <code>Estab</code></li>
<li><code>"10.1.1.8 AS65102 established but 0 prefixes received"</code> for an established peer with 0 prefixes</li></ul>
<p>Only lines that start with an IP address are neighbor rows. Ignore the banner and header lines. <code>asn</code> is the AS column, <code>state</code> the State column and <code>pfx</code> the PfxRcd column, which is empty when the session is down.</p>""",
    files={"bgp.txt": """BGP summary information for VRF default
Router identifier 10.0.0.1, local AS number 65001
Neighbor Status Codes: m - Under maintenance
  Neighbor         V AS           MsgRcvd   MsgSent  InQ OutQ  Up/Down State   PfxRcd PfxAcc
  10.1.1.0         4 65100          41231     41200    0    0    5d02h Estab   12     12
  10.1.1.2         4 65100          41100     41210    0    0    5d02h Estab   12     12
  10.1.1.4         4 65101              0         0    0    0 00:03:11 Active
  10.1.1.6         4 65101            102       110    0    0 00:00:45 Connect
  10.1.1.8         4 65102          41001     40999    0    0    3d11h Estab   0      0
"""},
    starter='''def parse_bgp(text):
    peers = {}
    # your code here
    return peers


def problems(peers):
    out = []
    # your code here
    return sorted(out)


peers = parse_bgp(open("bgp.txt").read())
for ip, p in peers.items():
    print(ip, p)
for line in problems(peers):
    print("PROBLEM:", line)
''',
    tests='''peers = parse_bgp(open("bgp.txt").read())
check("5 neighbors", len(peers), 5)
check("asn is int", peers.get("10.1.1.0", {}).get("asn"), 65100)
check("established pfx is int", peers.get("10.1.1.0", {}).get("pfx"), 12)
check("Active peer has pfx None", peers.get("10.1.1.4", {}).get("pfx", "missing"), None)
check("problems", problems(peers), [
    "10.1.1.4 AS65101 is Active",
    "10.1.1.6 AS65101 is Connect",
    "10.1.1.8 AS65102 established but 0 prefixes received",
])
''',
    hint="<code>fields = line.split()</code>; a neighbor row is one where <code>fields[0]</code> parses with <code>ipaddress.ip_address()</code> (wrap it in try/except ValueError). State is <code>fields[8]</code>; prefixes are <code>fields[9]</code> only if there are more than 9 fields.",
    solution='''import ipaddress


def parse_bgp(text):
    peers = {}
    for line in text.splitlines():
        fields = line.split()
        if not fields:
            continue
        try:
            ipaddress.ip_address(fields[0])
        except ValueError:
            continue  # banner or header line
        state = fields[8]
        pfx = int(fields[9]) if len(fields) > 9 else None
        peers[fields[0]] = {"asn": int(fields[2]), "state": state, "pfx": pfx}
    return peers


def problems(peers):
    out = []
    for ip, p in peers.items():
        if p["state"] != "Estab":
            out.append(f"{ip} AS{p['asn']} is {p['state']}")
        elif p["pfx"] == 0:
            out.append(f"{ip} AS{p['asn']} established but 0 prefixes received")
    return sorted(out)
''',
)

# ---------------------------------------------------------------- 3
ex(
    id="audit",
    title="Config compliance audit",
    skill="Configuration parsing and validation",
    minutes=20,
    prompt="""<p><code>leaf1.cfg</code> is a running config. Write <code>audit(config_text, required_global)</code> that returns a sorted list of findings:</p>
<ul><li><code>"global: missing 'aaa authorization exec default'"</code> for each required global line prefix that no top-level line starts with</li>
<li>For every interface with <code>switchport access vlan</code>: <code>"Ethernet3: missing description"</code> and/or <code>"Ethernet4: missing spanning-tree portfast"</code></li></ul>
<p>Top-level lines start in column 0. Indented lines belong to the block above them. <code>!</code> lines are separators. An interface without <code>switchport access vlan</code>, like Ethernet1, gets no findings.</p>""",
    files={"leaf1.cfg": """hostname leaf1
ntp server 10.0.0.50
logging host 10.0.0.60
!
interface Ethernet1
   description spine1-uplink
   no switchport
   ip address 10.1.1.1/31
!
interface Ethernet3
   switchport access vlan 10
   spanning-tree portfast
!
interface Ethernet4
   description server-b
   switchport access vlan 10
!
interface Ethernet5
   description server-c
   switchport access vlan 20
   spanning-tree portfast
!
management api http-commands
   no shutdown
!
"""},
    starter='''REQUIRED = ["ntp server", "logging host", "aaa authorization exec default"]


def audit(config_text, required_global):
    findings = []
    # your code here
    return sorted(findings)


for f in audit(open("leaf1.cfg").read(), REQUIRED):
    print(f)
''',
    tests='''REQ = ["ntp server", "logging host", "aaa authorization exec default"]
got = audit(open("leaf1.cfg").read(), REQ)
check("findings", got, [
    "Ethernet3: missing description",
    "Ethernet4: missing spanning-tree portfast",
    "global: missing 'aaa authorization exec default'",
])
check("routed port not flagged", any("Ethernet1" in f for f in got), False)
check("empty config reports every global", audit("", ["ntp server"]), ["global: missing 'ntp server'"])
''',
    hint="Build a dict of blocks: walk the lines; a line with no leading space starts a new block (<code>current = line.strip()</code>), an indented line is appended to <code>blocks[current]</code>. Then loop over blocks whose key starts with <code>interface </code>.",
    solution='''def audit(config_text, required_global):
    top_level = []
    blocks = {}
    current = None
    for raw in config_text.splitlines():
        if not raw.strip() or raw.strip() == "!":
            current = None
            continue
        if raw[0] not in " \\t":
            current = raw.strip()
            top_level.append(current)
            blocks[current] = []
        elif current is not None:
            blocks[current].append(raw.strip())

    findings = []
    for req in required_global:
        if not any(line.startswith(req) for line in top_level):
            findings.append(f"global: missing '{req}'")

    for name, body in blocks.items():
        if not name.startswith("interface "):
            continue
        intf = name.split()[1]
        if not any(l.startswith("switchport access vlan") for l in body):
            continue
        if not any(l.startswith("description") for l in body):
            findings.append(f"{intf}: missing description")
        if "spanning-tree portfast" not in body:
            findings.append(f"{intf}: missing spanning-tree portfast")
    return sorted(findings)
''',
)

# ---------------------------------------------------------------- 4
ex(
    id="logs",
    title="Syslog: find the flapping links",
    skill="Log processing",
    minutes=15,
    prompt="""<p><code>switch.log</code> is a syslog extract with some junk in it. Write <code>flap_report(lines, threshold=3)</code> returning a dict:</p>
<ul><li><code>"down_counts"</code>: interface name &rarr; number of <em>line protocol down</em> events</li>
<li><code>"flapping"</code>: sorted interfaces with at least <code>threshold</code> down events</li>
<li><code>"skipped"</code>: number of non-blank lines that aren't well-formed</li></ul>
<p>A well-formed line starts with a timestamp like <code>Dec  9 10:01:12</code>, then a hostname, a process name ending in <code>:</code>, then a message starting with <code>%</code>. Leave blank lines out of <code>"skipped"</code>. <code>lines</code> is a list of strings, one per log line.</p>
<p>You can do this with string methods, or with a pattern: <code>re.search(r"Interface (\\S+), changed state to down", line)</code> gives a match whose <code>.group(1)</code> is the interface name, or <code>None</code>.</p>""",
    files={"switch.log": """Dec  9 10:01:12 leaf1 Ebra: %LINEPROTO-5-UPDOWN: Line protocol on Interface Ethernet7, changed state to down
Dec  9 10:01:15 leaf1 Ebra: %LINEPROTO-5-UPDOWN: Line protocol on Interface Ethernet7, changed state to up
Dec  9 10:02:40 leaf1 Ebra: %LINEPROTO-5-UPDOWN: Line protocol on Interface Ethernet3, changed state to down
Dec  9 10:02:41 leaf1 Ebra: %LINEPROTO-5-UPDOWN: Line protocol on Interface Ethernet7, changed state to down
Dec  9 10:02:44 leaf1 Ebra: %LINEPROTO-5-UPDOWN: Line protocol on Interface Ethernet7, changed state to up
--- log rotated ---
Dec  9 10:03:02 leaf1 Ebra: %LINEPROTO-5-UPDOWN: Line protocol on Interface Ethernet3, changed state to up
Dec  9 10:03:30 leaf1 Ebra: %LINEPROTO-5-UPDOWN: Line protocol on Interface Ethernet12, changed state to down

Dec  9 10:04:01 leaf1 Ebra: %LINEPROTO-5-UPDOWN: Line protocol on Interface Ethernet7, changed state to down
Dec  9 10:04:05 leaf1 Ebra: %LINEPROTO-5-UPDOWN: Line protocol on Interface Ethernet7, changed state to up
Dec  9 10:05:00 leaf1 Bgp: %BGP-3-NOTIFICATION: sent to neighbor 10.1.1.4 (VRF default AS 65101) 6/2 (Cease/administrative shutdown)
Dec  9 10:05:30 leaf1 Ebra: %LINEPROTO-5-UPDOWN: Line protocol on Interface Ethernet3, changed state to down
Dec  9 10:06:10 leaf1 Ebra: %LINEPROTO-5-UPDOWN: Line protocol on Interface Ethernet3, changed state to up
Dec  9 10:06:12 leaf1 Ebra: %LINEPROTO-5-UPDOWN: Line protocol on Interface Ethernet3, changed state to down
truncated: Line protocol on Interface Ethernet9, changed state to down
Dec  9 10:07:00 leaf1 Ebra: %LINEPROTO-5-UPDOWN: Line protocol on Interface Ethernet7, changed state to down
"""},
    starter='''import re


def flap_report(lines, threshold=3):
    down_counts = {}
    skipped = 0
    # your code here
    flapping = []
    return {"down_counts": down_counts, "flapping": flapping, "skipped": skipped}


with open("switch.log") as f:
    report = flap_report(f.readlines())
print(report)
''',
    tests='''with open("switch.log") as f:
    r = flap_report(f.readlines())
check("down counts", dict(r["down_counts"]), {"Ethernet7": 4, "Ethernet3": 3, "Ethernet12": 1})
check("flapping at 3", r["flapping"], ["Ethernet3", "Ethernet7"])
check("skipped junk lines", r["skipped"], 2)
with open("switch.log") as f:
    check("threshold 4", flap_report(f.readlines(), threshold=4)["flapping"], ["Ethernet7"])
check("empty input", flap_report([]), {"down_counts": {}, "flapping": [], "skipped": 0})
''',
    hint="One regex for well-formed lines: <code>r\"^[A-Z][a-z]{2}\\s+\\d{1,2} \\d\\d:\\d\\d:\\d\\d \\S+ \\S+: %\"</code>, and a second to pull the interface from down events: <code>r\"Interface (\\S+), changed state to down\"</code>. <code>collections.Counter</code> saves some typing.",
    solution='''import re
from collections import Counter

WELL_FORMED = re.compile(r"^[A-Z][a-z]{2}\\s+\\d{1,2} \\d\\d:\\d\\d:\\d\\d \\S+ \\S+: %")
DOWN = re.compile(r"Interface (\\S+), changed state to down")


def flap_report(lines, threshold=3):
    down_counts = Counter()
    skipped = 0
    for line in lines:
        line = line.rstrip("\\n")
        if not line.strip():
            continue
        if not WELL_FORMED.match(line):
            skipped += 1
            continue
        m = DOWN.search(line)
        if m:
            down_counts[m.group(1)] += 1
    flapping = sorted(i for i, n in down_counts.items() if n >= threshold)
    return {"down_counts": dict(down_counts), "flapping": flapping, "skipped": skipped}
''',
)

# ---------------------------------------------------------------- 5
ex(
    id="debug",
    title="Debug: the utilization report is lying",
    skill="Debugging and error handling",
    minutes=15,
    prompt="""<p>A teammate wrote <code>hot_links(rows)</code>. It's supposed to return interfaces whose <code>max(in, out) / speed</code> is <strong>at or above 80%</strong>, as <code>(interface, percent)</code> tuples with percent rounded to 1 decimal, <strong>busiest first</strong>. Each row is interface, in, out, speed, separated by commas, with no header. Spaces around a value should be removed. Rows with missing, non-numeric or extra/too few fields, or a speed of 0, should be skipped, not crash the script.</p>
<p>It fails on almost every count. Run it, read the traceback, and fix it one bug at a time. Before you change each line, be sure you can explain what's wrong with it.</p>""",
    files={"util.csv": """Ethernet1,85000,40000,100000
Ethernet2,79000,10,100000
Ethernet3,9500,9900,10000
Ethernet4,8000,100,10000
Ethernet5,N/A,100,10000
Ethernet6,100,100,0
Ethernet7,500,600
 Ethernet8 , 9000 , 1000 , 10000
"""},
    starter='''def hot_links(rows):
    result = []
    for row in rows[1:]:
        intf, rx, tx, speed = row.split(",")
        util = max(rx, tx) / speed
        if util > 0.8:
            result.append((intf, round(util * 100)))
    return sorted(result)


rows = open("util.csv").read().splitlines()
print(hot_links(rows))
''',
    tests='''rows = open("util.csv").read().splitlines()
check("hot links", hot_links(rows), [("Ethernet3", 99.0), ("Ethernet8", 90.0), ("Ethernet1", 85.0), ("Ethernet4", 80.0)])
check("empty input", hot_links([]), [])
''',
    hint="There are seven bugs: the slice that drops a real row, strings never converted to numbers (so <code>max</code> compares text), <code>&gt;</code> where it should be <code>&gt;=</code>, rounding to 0 decimals, sorting by name not by percent, no stripping of spaces, and no protection against bad rows (ValueError, ZeroDivisionError, wrong field count).",
    solution='''def hot_links(rows):
    result = []
    for row in rows:                      # bug 1: rows[1:] dropped Ethernet1 (no header)
        fields = [f.strip() for f in row.split(",")]   # bug 6: stray spaces
        if len(fields) != 4:              # bug 7: wrong field count crashed unpacking
            continue
        intf, rx, tx, speed = fields
        try:
            rx, tx, speed = float(rx), float(tx), float(speed)   # bug 2: strings
            util = max(rx, tx) / speed
        except (ValueError, ZeroDivisionError):                 # bug 7: N/A and speed 0
            continue
        if util >= 0.8:                   # bug 3: boundary is inclusive
            result.append((intf, round(util * 100, 1)))        # bug 4: 1 decimal
    return sorted(result, key=lambda r: r[1], reverse=True)    # bug 5: busiest first
''',
)

# ---------------------------------------------------------------- 6
ex(
    id="inventory",
    title="Validate an inventory CSV",
    skill="Validation and error handling",
    minutes=15,
    prompt="""<p>Write <code>validate_inventory(path)</code> for <code>inventory.csv</code>. Return a list of <code>(line_number, message)</code> tuples in file order, where the header is line 1. Flag:</p>
<ul><li>a missing or invalid <code>mgmt_ip</code> (use the <code>ipaddress</code> module)</li>
<li>a <code>vlan</code> that isn't an integer from 1 to 4094</li>
<li>a duplicate <code>hostname</code> or a duplicate <code>mgmt_ip</code> (mention the line it was first seen on)</li></ul>
<p>If the file doesn't exist, return <code>[(0, "...not found...")]</code> instead of a traceback. Word the messages however you like, but each must name the column at fault (<code>mgmt_ip</code>, <code>vlan</code> or <code>hostname</code>), and a duplicate must include the first line number.</p>
<p><code>ipaddress.ip_address(text)</code> raises a <code>ValueError</code> when the text isn't a valid IP. <code>csv.DictReader(f)</code> gives each row as a dict, and its <code>line_num</code> is the current line number. Opening a missing file raises <code>FileNotFoundError</code>.</p>""",
    files={"inventory.csv": """hostname,mgmt_ip,vlan
leaf1,10.0.0.11,100
leaf2,10.0.0.12,100
leaf3,10.0.0.312,100
leaf4,10.0.0.14,5000
leaf2,10.0.0.15,100
leaf6,10.0.0.11,100
leaf7,,100
"""},
    starter='''import csv
import ipaddress


def validate_inventory(path):
    errors = []
    # your code here
    return errors


for line_no, msg in validate_inventory("inventory.csv"):
    print(f"line {line_no}: {msg}")
''',
    tests='''got = validate_inventory("inventory.csv")
check("lines flagged", [n for n, _ in got], [4, 5, 6, 7, 8])
kw = {4: "ip", 5: "vlan", 6: "hostname", 7: "ip", 8: "ip"}
check("right keyword on each line", all(kw[n] in m.lower() for n, m in got if n in kw), True)
check("dup mentions first line", any(n == 6 and "3" in m for n, m in got), True)
missing = validate_inventory("no_such_file.csv")
check("missing file handled", len(missing) == 1 and missing[0][0] == 0 and "not found" in missing[0][1].lower(), True)
''',
    hint="<code>csv.DictReader</code> gives you <code>reader.line_num</code> after each row. Keep two dicts, <code>seen_host</code> and <code>seen_ip</code>, mapping a value to the line it first appeared on. Wrap <code>open()</code> in <code>try/except FileNotFoundError</code>.",
    solution='''import csv
import ipaddress


def validate_inventory(path):
    errors = []
    seen_host, seen_ip = {}, {}
    try:
        f = open(path, newline="")
    except FileNotFoundError:
        return [(0, f"inventory file not found: {path}")]
    with f:
        reader = csv.DictReader(f)
        for row in reader:
            n = reader.line_num
            host = (row.get("hostname") or "").strip()
            ip = (row.get("mgmt_ip") or "").strip()
            vlan = (row.get("vlan") or "").strip()

            if not ip:
                errors.append((n, "missing mgmt_ip"))
            else:
                try:
                    ipaddress.ip_address(ip)
                except ValueError:
                    errors.append((n, f"invalid mgmt_ip '{ip}'"))
                else:
                    if ip in seen_ip:
                        errors.append((n, f"duplicate mgmt_ip '{ip}' (first seen line {seen_ip[ip]})"))
                    else:
                        seen_ip[ip] = n

            if not vlan.isdigit() or not 1 <= int(vlan) <= 4094:
                errors.append((n, f"vlan '{vlan}' out of range 1-4094"))

            if host in seen_host:
                errors.append((n, f"duplicate hostname '{host}' (first seen line {seen_host[host]})"))
            else:
                seen_host[host] = n
    return errors
''',
)

# ---------------------------------------------------------------- 7
ex(
    id="overlap",
    title="Overlapping subnets",
    skill="Validation with ipaddress",
    minutes=10,
    prompt="""<p>Given a list of <code>(interface, "ip/prefix")</code> pairs, write <code>find_overlaps(entries)</code> that returns every pair of interfaces whose <em>networks</em> overlap. Each pair is a sorted tuple and the whole list is sorted. Entries that aren't valid addresses are ignored, but <code>bad_entries(entries)</code> should return their interface names so the operator knows, as a list in the order given.</p>
<p><code>ipaddress.ip_interface("10.1.1.1/31").network</code> gives the network an address sits in, or raises a <code>ValueError</code> if it isn't valid. <code>net_a.overlaps(net_b)</code> is True when two networks share addresses. For the entries below, the answer is <code>[("Ethernet1", "Ethernet9"), ("Vlan10", "Vlan20")]</code>.</p>""",
    files={},
    starter='''import ipaddress

ENTRIES = [
    ("Ethernet1", "10.1.1.1/31"),
    ("Ethernet2", "10.1.1.3/31"),
    ("Vlan10", "192.168.10.1/24"),
    ("Vlan20", "192.168.10.129/25"),
    ("Loopback0", "10.0.0.1/32"),
    ("Vlan30", "192.168.30.1/24"),
    ("Ethernet9", "10.1.1.0/31"),
    ("Ethernet10", "300.1.1.1/24"),
]


def find_overlaps(entries):
    # your code here
    return []


def bad_entries(entries):
    # your code here
    return []


print(find_overlaps(ENTRIES))
print("bad:", bad_entries(ENTRIES))
''',
    tests='''check("overlaps", find_overlaps(ENTRIES), [("Ethernet1", "Ethernet9"), ("Vlan10", "Vlan20")])
check("bad entries", bad_entries(ENTRIES), ["Ethernet10"])
check("no overlaps", find_overlaps([("a", "10.0.0.1/30"), ("b", "10.0.0.5/30")]), [])
''',
    hint="<code>ipaddress.ip_interface(\"10.1.1.1/31\").network</code> gives the network; <code>net_a.overlaps(net_b)</code> does the test. <code>itertools.combinations(items, 2)</code> gives every pair once.",
    solution='''import ipaddress
from itertools import combinations


def _parse(entries):
    good, bad = [], []
    for name, addr in entries:
        try:
            good.append((name, ipaddress.ip_interface(addr).network))
        except ValueError:
            bad.append(name)
    return good, bad


def find_overlaps(entries):
    good, _ = _parse(entries)
    pairs = []
    for (a, net_a), (b, net_b) in combinations(good, 2):
        if net_a.overlaps(net_b):
            pairs.append(tuple(sorted((a, b))))
    return sorted(pairs)


def bad_entries(entries):
    return _parse(entries)[1]
''',
)

# ---------------------------------------------------------------- 8
ex(
    id="arpmac",
    title="Where is this host plugged in? (ARP + MAC join)",
    skill="Combining two outputs",
    minutes=15,
    prompt="""<p><code>arp.txt</code> maps IPs to MACs; <code>mac.txt</code> maps MACs to ports. Write <code>locate(arp_text, mac_text)</code> returning a dict of <code>ip &rarr; port</code> for every ARP entry whose MAC is learned on an <strong>Ethernet</strong> port (skip entries learned only on Port-Channels or the CPU).</p>
<p>The two outputs format MACs differently (<code>0050.56aa.0001</code> vs <code>00:50:56:aa:00:01</code>). Write <code>normalize_mac(mac)</code> so every format comes out as the same 12 lowercase hex digits, and use it before you compare. Give each port the way <code>mac.txt</code> writes it, like <code>Et3</code>.</p>""",
    files={
        "arp.txt": """Address         Age (sec)  Hardware Addr   Interface
10.10.10.11       0:01:12  0050.56aa.0001  Vlan10, Ethernet3
10.10.10.12       0:00:40  0050.56aa.0002  Vlan10, Ethernet4
10.10.10.13       0:02:03  0050.56aa.0003  Vlan10, Port-Channel10
10.10.20.21       0:00:05  0050.56bb.0021  Vlan20, Ethernet5
10.10.20.99             -  0050.56bb.0099  Vlan20, not learned
""",
        "mac.txt": """          Mac Address Table
------------------------------------------------------------------
Vlan    Mac Address            Type        Ports      Moves   Last Move
----    -----------            ----        -----      -----   ---------
  10    00:50:56:aa:00:01      DYNAMIC     Et3        1       0:01:10 ago
  10    00:50:56:AA:00:02      DYNAMIC     Et4        1       0:00:39 ago
  10    00:50:56:aa:00:03      DYNAMIC     Po10       2       0:02:01 ago
  20    00:50:56:bb:00:21      DYNAMIC     Et5        1       0:00:04 ago
   1    00:1c:73:00:00:01      STATIC      CPU
Total Mac Addresses for this criterion: 5
""",
    },
    starter='''def normalize_mac(mac):
    # turn any format into 12 lowercase hex digits
    return mac


def locate(arp_text, mac_text):
    result = {}
    # your code here
    return result


print(locate(open("arp.txt").read(), open("mac.txt").read()))
''',
    tests='''got = locate(open("arp.txt").read(), open("mac.txt").read())
check("located hosts", got, {"10.10.10.11": "Et3", "10.10.10.12": "Et4", "10.10.20.21": "Et5"})
check("normalize dotted", normalize_mac("0050.56AA.0001"), normalize_mac("00:50:56:aa:00:01"))
''',
    hint="<code>normalize_mac</code>: lowercase, then drop every <code>.</code>, <code>:</code> and <code>-</code>. Build <code>mac_to_port</code> from mac.txt rows that have at least 4 fields and a port starting with <code>Et</code>, then walk arp.txt.",
    solution='''def normalize_mac(mac):
    return mac.lower().replace(".", "").replace(":", "").replace("-", "")


def locate(arp_text, mac_text):
    mac_to_port = {}
    for line in mac_text.splitlines():
        f = line.split()
        if len(f) >= 4 and f[0].isdigit() and f[3].startswith("Et"):
            mac_to_port[normalize_mac(f[1])] = f[3]

    result = {}
    for line in arp_text.splitlines()[1:]:
        f = line.split()
        if len(f) < 3:
            continue
        port = mac_to_port.get(normalize_mac(f[2]))
        if port:
            result[f[0]] = port
    return result
''',
)


# A first nudge before the source's hint, so the hints go from gentle to specific.
FIRST_HINTS = {
    "intstatus": "Print line.split() for the Et4 row. The blank name shifts every field after it, so split() can't tell the columns apart.",
    "bgp": "Not every line is a neighbor. Find a test that only neighbor rows pass.",
    "audit": "Two jobs: collect the top-level lines, and collect the lines inside each interface block.",
    "logs": "Count down events per interface in a dict, and count junk lines separately.",
    "debug": "Run it first and read the last line of the traceback. Fix one bug, run again.",
    "inventory": "Read the file with csv.DictReader so each row is a dict keyed by the header.",
    "overlap": "ipaddress can turn \"10.1.1.1/31\" into the network it sits in.",
    "arpmac": "The same MAC is written two ways. Make both into one format before comparing.",
}


def _program(e):
    """The reference answer as a whole program: the solution's functions, then the starter's data and driver."""
    starter = e["starter"]
    head = starter.split("\ndef ", 1)[0] if not starter.startswith("def ") else ""
    data = "\n".join(l for l in head.splitlines() if not l.startswith(("import ", "from "))).strip()
    driver = starter.rsplit("\n\n\n", 1)[1]
    parts = [e["solution"].rstrip()] + ([data] if data else []) + [driver]
    return "\n\n\n".join(parts)


LABS = [
    Lab(
        id=f"lab-{e['id']}",
        title=e["title"],
        prompt=e["prompt"],
        files=e["files"],
        starter=e["starter"],
        solution=_program(e),
        checks=e["tests"],
        hints=[FIRST_HINTS[e["id"]], e["hint"]],
    )
    for e in EXERCISES
]
