"""Level 4 drills: the same recipe with one twist each. Used by recall.py."""

STATUS = """Port   Name            Status       Vlan   Duplex  Speed  Type
Et1    spine1-uplink   connected    routed full    100G   100GBASE-SR4
Et2                    notconnect   10     auto    auto   10GBASE-T
Et3    web 01          errdisabled  10     auto    auto   10GBASE-T
Et4    db-01           connected    20     full    10G    10GBASE-T

Et5                    connected    20     full    10G    10GBASE-T
Et6    backup link     notconnect   30     auto    auto   10GBASE-T
"""

TWISTS = [
    dict(
        name="blank descriptions: count from the end",
        ask="Return a list of the ports whose Status is notconnect or errdisabled. Careful: some Name cells are blank and some have spaces.",
        text=STATUS,
        hints=[
            "The twist: line.split() gives a different number of fields when Name is blank (Et2) or has a space (Et3 'web 01'). "
            "So parts[2] isn't always the Status. Run print(parts) in your loop and look.",
            "The fix: the LAST five columns (Status Vlan Duplex Speed Type) are always single words. "
            "So count from the end: parts[-1] is Type, parts[-2] is Speed ... parts[-5] is Status. Every row, no matter what Name looks like.",
            "Everything else is the normal recipe: results = [], loop, skip blank lines and the 'Port' header, parts = line.split().",
            "Step 5 code:\n        if parts[-5] == \"notconnect\" or parts[-5] == \"errdisabled\":\n            results.append(parts[0])",
        ],
        solution='''def solve(text):
    results = []
    for line in text.splitlines():
        if not line.strip() or line.startswith("Port"):
            continue
        parts = line.split()
        if parts[-5] == "notconnect" or parts[-5] == "errdisabled":
            results.append(parts[0])
    return results
'''),
    dict(
        name="descriptions with spaces: rebuild the Name",
        ask="Return a dict mapping each port to its description. A blank description should be an empty string \"\". 'web 01' must stay 'web 01'.",
        text=STATUS,
        hints=[
            "Same twist as the count-from-the-end drill: the port is parts[0], and the last five fields are the fixed columns. "
            "Whatever is in between is the Name, which may be zero, one or two words.",
            "parts[1:-5] is a slice: everything from position 1 up to (not including) the fifth from the end. "
            "For Et3 that's ['web', '01']. For Et2 it's [] (empty).",
            "To glue a list of words back into one string with a space between them: \" \".join(words). "
            "\" \".join(['web', '01']) gives 'web 01', and \" \".join([]) gives ''.",
            "Step 5 code (it's a map drill, so results starts as {}):\n        results[parts[0]] = \" \".join(parts[1:-5])",
        ],
        solution='''def solve(text):
    results = {}
    for line in text.splitlines():
        if not line.strip() or line.startswith("Port"):
            continue
        parts = line.split()
        results[parts[0]] = " ".join(parts[1:-5])
    return results
'''),
    dict(
        name="total prefixes from established peers",
        ask="Return one number: the total PfxRcd across peers whose State is Estab.",
        text="""Neighbor     AS      State    PfxRcd
10.0.0.1     65001   Estab    120
10.0.0.2     65001   Active   0

10.0.0.3     65002   Estab    98
10.0.0.4     65003   Estab    7
""",
        hints=[
            "The twist: the answer is a single number, not a list. So step 1 starts a counter instead of a list:  total = 0",
            "Inside the loop, for the lines you want, add to it:  total = total + int(parts[3])  "
            "(the number is text until you int() it).",
            "Normal recipe otherwise: loop, skip blanks and the 'Neighbor' header, split. At the end:  return total",
            "Step 5 code:\n        if parts[2] == \"Estab\":\n            total = total + int(parts[3])",
        ],
        solution='''def solve(text):
    total = 0
    for line in text.splitlines():
        if not line.strip() or line.startswith("Neighbor"):
            continue
        parts = line.split()
        if parts[2] == "Estab":
            total = total + int(parts[3])
    return total
'''),
    dict(
        name="the worst port",
        ask="Return the name of the one port with the most InErrors.",
        text="""Port    InErrors   OutErrors
Et1     0          0
Et2     2451       3
Et3     99         0

Et4     3020       12
Et5     12         0
""",
        hints=[
            "The twist: you're hunting for the biggest, so keep two notes as you go: the most errors seen so far, and which port had them. "
            "Start them as  most = -1  and  worst = None  (-1 so the first real number always beats it).",
            "For each line: n = int(parts[1]). If n is bigger than most, you found a new leader: update both notes.",
            "After the loop,  return worst  (the port name, not the number).",
            "Step 5 code:\n        n = int(parts[1])\n        if n > most:\n            most = n\n            worst = parts[0]",
        ],
        solution='''def solve(text):
    most = -1
    worst = None
    for line in text.splitlines():
        if not line.strip() or line.startswith("Port"):
            continue
        parts = line.split()
        n = int(parts[1])
        if n > most:
            most = n
            worst = parts[0]
    return worst
'''),
    dict(
        name="duplicate IPs in a CSV",
        ask="text is CSV, with commas between the fields. Return a sorted list of the IP addresses used by more than one host.",
        text="""hostname,ip,site
leaf1,10.0.0.1,dc1
leaf2,10.0.0.2,dc1

leaf3,10.0.0.1,dc2
spine1,10.0.0.9,dc1
spine2,10.0.0.2,dc2
""",
        hints=[
            "Twist 1: it's CSV, so split on commas:  parts = line.split(\",\")  . Then parts[1] is the IP. The header starts with 'hostname'.",
            "Twist 2: it's two passes. First count how many times each IP shows up (the count recipe: counts[ip] = counts.get(ip, 0) + 1).",
            "Then, after the counting loop, loop over the counts and keep the IPs with a count above 1:\n"
            "    for ip, n in counts.items():\n        if n > 1:\n            results.append(ip)",
            "Finally  return sorted(results)  so the order is predictable.",
        ],
        solution='''def solve(text):
    counts = {}
    for line in text.splitlines():
        if not line.strip() or line.startswith("hostname"):
            continue
        parts = line.split(",")
        counts[parts[1]] = counts.get(parts[1], 0) + 1
    results = []
    for ip, n in counts.items():
        if n > 1:
            results.append(ip)
    return sorted(results)
'''),
    dict(
        name="config audit: interfaces with no description",
        ask="This is a running config. Return a list of the interfaces that have no description line, in order.",
        text="""hostname leaf1
!
interface Ethernet1
   description spine1-uplink
   mtu 9214
!
interface Ethernet2
   mtu 9214
!
interface Ethernet3
   description server-a
!
interface Ethernet4
   shutdown
!
""",
        hints=[
            "The twist: a description line doesn't say which interface it belongs to. It belongs to the last 'interface' line above it. "
            "So keep a note of which interface you're under:  current = None  before the loop.",
            "Keep two lists: every interface you see, and the ones that had a description. "
            "When a line starts with 'interface ', set current = line.split()[1] and append it to the first list.",
            "When line.strip() starts with 'description' (the config indents it, hence strip), append current to the second list.",
            "After the loop, keep the interfaces that aren't in the described list:\n"
            "    for name in interfaces:\n        if name not in described:\n            results.append(name)",
        ],
        solution='''def solve(text):
    interfaces = []
    described = []
    current = None
    for line in text.splitlines():
        if line.startswith("interface "):
            current = line.split()[1]
            interfaces.append(current)
        elif line.strip().startswith("description"):
            described.append(current)
    results = []
    for name in interfaces:
        if name not in described:
            results.append(name)
    return results
'''),
    dict(
        name="two conditions at once",
        ask="Return a list of the ports that are connected AND in VLAN 10.",
        text="""Port    Status       Vlan
Et1     connected    10
Et2     notconnect   10

Et3     connected    20
Et4     connected    10
""",
        hints=[
            "The twist: two tests on one line. Python joins them with  and  (both must be true) or  or  (either one).",
            "The VLAN is text here, so compare it to the text \"10\", not the number 10.",
            "Normal recipe otherwise.",
            "Step 5 code:\n        if parts[1] == \"connected\" and parts[2] == \"10\":\n            results.append(parts[0])",
        ],
        solution='''def solve(text):
    results = []
    for line in text.splitlines():
        if not line.strip() or line.startswith("Port"):
            continue
        parts = line.split()
        if parts[1] == "connected" and parts[2] == "10":
            results.append(parts[0])
    return results
'''),
    dict(
        name="VLANs in use, no repeats",
        ask="Return a sorted list of the VLANs in use, as numbers, each listed once.",
        text="""Port    Status       Vlan
Et1     connected    30
Et2     notconnect   10
Et3     connected    20

Et4     connected    10
Et5     connected    30
""",
        hints=[
            "The twist: no repeats. Before you append, check it isn't already there:  if vlan not in results:",
            "The task wants numbers, so convert first:  vlan = int(parts[2])",
            "At the end,  return sorted(results)",
            "Step 5 code:\n        vlan = int(parts[2])\n        if vlan not in results:\n            results.append(vlan)",
        ],
        solution='''def solve(text):
    results = []
    for line in text.splitlines():
        if not line.strip() or line.startswith("Port"):
            continue
        parts = line.split()
        vlan = int(parts[2])
        if vlan not in results:
            results.append(vlan)
    return sorted(results)
'''),
]
