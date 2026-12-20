"""Recall drills, levels 1-3: the core parsing recipe with less help each level.

Carried over from the CoreWeave prep kit (learn/recall.py).
"""

# ---------------------------------------------------------------- the drills
# kind "collect": return a list.  kind "count": return a dict of counts.  kind "map": return a dict.
TASKS = [
    dict(
        name="ports not connected", kind="collect", skip="Port",
        ask="Return a list of the ports whose Status is not connected.",
        text="""Port    Status       Vlan
Et1     connected    10
Et2     notconnect   10

Et3     connected    20
Et4     errdisabled  20
Et5     notconnect   30
""",
        solution='''def solve(text):
    results = []
    for line in text.splitlines():
        if not line.strip() or line.startswith("Port"):
            continue
        parts = line.split()
        if parts[1] != "connected":
            results.append(parts[0])
    return results
'''),
    dict(
        name="BGP peers not established", kind="collect", skip="Neighbor",
        ask="Return a list of the neighbors whose State is not Estab.",
        text="""Neighbor     AS      State    PfxRcd
10.0.0.1     65001   Estab    120
10.0.0.2     65001   Active   0
10.0.0.3     65002   Estab    98

10.0.0.4     65003   Idle     0
""",
        solution='''def solve(text):
    results = []
    for line in text.splitlines():
        if not line.strip() or line.startswith("Neighbor"):
            continue
        parts = line.split()
        if parts[2] != "Estab":
            results.append(parts[0])
    return results
'''),
    dict(
        name="ports with input errors", kind="collect", skip="Port",
        ask="Return a list of the ports with more than 100 InErrors. (The numbers are text until you int() them.)",
        text="""Port    InErrors   OutErrors
Et1     0          0
Et2     2451       3
Et3     99         0

Et4     101        12
""",
        solution='''def solve(text):
    results = []
    for line in text.splitlines():
        if not line.strip() or line.startswith("Port"):
            continue
        parts = line.split()
        if int(parts[1]) > 100:
            results.append(parts[0])
    return results
'''),
    dict(
        name="MTU mismatches", kind="collect", skip="Port",
        ask="Every fabric port should have MTU 9214. Return a list of the ports that don't.",
        text="""Port    MTU     Status
Et1     9214    up
Et2     1500    up
Et3     9214    up

Et4     9000    down
""",
        solution='''def solve(text):
    results = []
    for line in text.splitlines():
        if not line.strip() or line.startswith("Port"):
            continue
        parts = line.split()
        if int(parts[1]) != 9214:
            results.append(parts[0])
    return results
'''),
    dict(
        name="ports facing spines", kind="collect", skip="Local",
        ask="From LLDP neighbors, return a list of the local ports whose neighbor name starts with spine.",
        text="""Local   Neighbor       RemotePort
Et1     spine1         Et3
Et2     spine2         Et3
Et9     server-a       eth0

Et10    border-leaf1   Et49
""",
        solution='''def solve(text):
    results = []
    for line in text.splitlines():
        if not line.strip() or line.startswith("Local"):
            continue
        parts = line.split()
        if parts[1].startswith("spine"):
            results.append(parts[0])
    return results
'''),
    dict(
        name="count link-down events", kind="count_if", skip="#",
        ask="Return a dict counting how many times each port went down, like {'Et5': 2}. Ignore up events.",
        text="""# time   device  port  event
10:01    leaf1   Et5   down
10:02    leaf1   Et5   up
10:03    leaf1   Et9   down

10:04    leaf1   Et5   down
10:05    leaf1   Et9   up
""",
        solution='''def solve(text):
    results = {}
    for line in text.splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        parts = line.split()
        if parts[3] == "down":
            results[parts[2]] = results.get(parts[2], 0) + 1
    return results
'''),
    dict(
        name="count ports per VLAN", kind="count", skip="Port",
        ask="Return a dict counting how many ports are in each VLAN, like {'10': 2}. Keep the VLAN as text.",
        text="""Port    Status       Vlan
Et1     connected    10
Et2     notconnect   10

Et3     connected    20
Et4     connected    10
Et5     connected    30
""",
        solution='''def solve(text):
    results = {}
    for line in text.splitlines():
        if not line.strip() or line.startswith("Port"):
            continue
        parts = line.split()
        results[parts[2]] = results.get(parts[2], 0) + 1
    return results
'''),
    dict(
        name="count BGP states", kind="count", skip="Neighbor",
        ask="Return a dict counting peers in each State, like {'Estab': 2}.",
        text="""Neighbor     AS      State    PfxRcd
10.0.0.1     65001   Estab    120
10.0.0.2     65001   Active   0

10.0.0.3     65002   Estab    98
10.0.0.4     65003   Active   0
10.0.0.5     65003   Idle     0
""",
        solution='''def solve(text):
    results = {}
    for line in text.splitlines():
        if not line.strip() or line.startswith("Neighbor"):
            continue
        parts = line.split()
        results[parts[2]] = results.get(parts[2], 0) + 1
    return results
'''),
    dict(
        name="ARP table to dict", kind="map", skip="Address",
        ask="Return a dict mapping each IP address to its MAC address.",
        text="""Address        Age   MAC              Interface
10.1.1.10      0     aabb.cc00.0001   Vlan10
10.1.1.11      4     aabb.cc00.0002   Vlan10

10.1.2.20      1     aabb.cc00.0003   Vlan20
""",
        solution='''def solve(text):
    results = {}
    for line in text.splitlines():
        if not line.strip() or line.startswith("Address"):
            continue
        parts = line.split()
        results[parts[0]] = parts[2]
    return results
'''),
    dict(
        name="LLDP to dict", kind="map", skip="Local",
        ask="Return a dict mapping each local port to its neighbor name.",
        text="""Local   Neighbor       RemotePort
Et1     spine1         Et3

Et2     spine2         Et3
Et9     server-a       eth0
""",
        solution='''def solve(text):
    results = {}
    for line in text.splitlines():
        if not line.strip() or line.startswith("Local"):
            continue
        parts = line.split()
        results[parts[0]] = parts[1]
    return results
'''),
]

# ---------------------------------------------------------------- level 1 and 2 templates
LEVEL1 = {
    "collect": '''def solve(text):
    results = ____                      # 1. start an empty list
    for line in text.____():            # 2. loop over every line
        if not line.____() or line.startswith(____):
            ____                        # 3. skip blank lines and the header
        parts = line.____()             # 4. chop the line into fields
        if ____:                        # 5. is this line one we want?
            results.____(____)          #    keep the field we want
    return ____                         # 6. hand the answer back
''',
    "count": '''def solve(text):
    results = ____                      # 1. start an empty dict
    for line in text.____():            # 2. loop over every line
        if not line.____() or line.startswith(____):
            ____                        # 3. skip blank lines and the header
        parts = line.____()             # 4. chop the line into fields
        results[____] = results.get(____, 0) + 1   # 5. add one to this key's count
    return ____                         # 6. hand the answer back
''',
    "count_if": '''def solve(text):
    results = ____                      # 1. start an empty dict
    for line in text.____():            # 2. loop over every line
        if not line.____() or line.startswith(____):
            ____                        # 3. skip blank lines and the header
        parts = line.____()             # 4. chop the line into fields
        if ____:                        # 5. is this line one we want?
            results[____] = results.get(____, 0) + 1   # add one to this key's count
    return ____                         # 6. hand the answer back
''',
    "map": '''def solve(text):
    results = ____                      # 1. start an empty dict
    for line in text.____():            # 2. loop over every line
        if not line.____() or line.startswith(____):
            ____                        # 3. skip blank lines and the header
        parts = line.____()             # 4. chop the line into fields
        results[____] = ____            # 5. store key -> value
    return ____                         # 6. hand the answer back
''',
}

LEVEL2 = '''def solve(text):
    # 1. start an empty {box}
    # 2. loop over every line
    # 3. skip blank lines and the header
    # 4. chop the line into fields
    # 5. {step5}
    # 6. hand the answer back
    pass   # delete this line once you've written your code
'''
STEP5 = {"collect": "if this line is one we want, keep the field we want",
         "count": "add one to the count for this key",
         "count_if": "if this line is one we want, add one to the count for its key",
         "map": "store key -> value"}
BOX = {"collect": "list", "count": "dict", "count_if": "dict", "map": "dict"}

LEVEL3 = '''def solve(text):
    pass   # your code here
'''
