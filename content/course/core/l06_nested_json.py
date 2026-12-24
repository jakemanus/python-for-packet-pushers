"""Core lesson 6: nested JSON. Migrated from CoreWeave-Prep lessons.py lesson 17."""
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, Reorder, Variant

TEXT = '''text = """{"interfaces": {
  "Ethernet1": {"status": "up", "mtu": 9214},
  "Ethernet2": {"status": "down", "mtu": 1500},
  "Ethernet3": {"status": "down", "mtu": 9214}
}}"""
data = json.loads(text)
'''

LESSON = Lesson(
    id="core-l06",
    title="Nested JSON: follow the path",
    minutes=8,
    steps=[
        Explain(
            id="core-l06-explain",
            body=(
                "<p>Real device JSON is <b>nested</b>: dicts inside dicts. Read it like a file path, one bracket at a time:</p>"
                "<p><code>data[\"vrfs\"][\"default\"][\"peers\"]</code> means inside <code>vrfs</code>, then inside <code>default</code>, then inside <code>peers</code>.</p>"
                "<ul><li>Lost? Print the keys at each level: <code>print(data.keys())</code>, then <code>print(data[\"vrfs\"].keys())</code>.</li>"
                "<li>Save the deep part in a short name: <code>peers = data[\"vrfs\"][\"default\"][\"peers\"]</code>.</li>"
                "<li>Loop with <code>.items()</code>. For peers, each key is an IP and each value is that peer's details.</li></ul>"
            ),
            example=(
                "import json\n\n"
                'text = """{"vrfs": {"default": {"peers": {\n'
                '  "10.0.0.1": {"peerState": "Established", "prefixReceived": 120},\n'
                '  "10.0.0.2": {"peerState": "Active", "prefixReceived": 0}\n'
                '}}}}"""\n'
                "data = json.loads(text)\n"
                "print(data.keys())\n"
                'peers = data["vrfs"]["default"]["peers"]\n'
                "for ip, info in peers.items():\n"
                '    print(ip, "is", info["peerState"])\n'
            ),
        ),
        Predict(
            id="core-l06-predict",
            prompt="What does this print?",
            note="<p>Read the square brackets left to right. Each one looks up a key in what the one before it gave you. A key that doesn't exist raises a <code>KeyError</code>.</p>",
            code='data = {"vrfs": {"default": {"peers": {"10.0.0.1": {"peerState": "Active"}}}}}\nprint(data["vrfs"]["default"]["peers"]["10.0.0.1"]["peerState"])',
            options=["Active", "10.0.0.1", "default", "KeyError"],
            answer=0,
        ),
        Reorder(
            id="core-l06-reorder",
            prompt="Put the lines in order so it prints the BGP peers that aren't Established: ['10.0.0.2']",
            note=(
                "<ul><li>Each pair of square brackets goes one level deeper into the data.</li>"
                "<li><code>.items()</code> gives each peer's IP and its details, here as <code>ip</code> and <code>info</code>.</li>"
                "<li>A variable has to be set before a line can use it.</li></ul>"
            ),
            setup='data = {"vrfs": {"default": {"peers": {"10.0.0.1": {"peerState": "Established"}, "10.0.0.2": {"peerState": "Active"}}}}}',
            lines=[
                'peers = data["vrfs"]["default"]["peers"]',
                "stuck = []",
                "for ip, info in peers.items():",
                '    if info["peerState"] != "Established":',
                "        stuck.append(ip)",
                "print(stuck)",
            ],
        ),
        AnotherWay(
            id="core-l06-another",
            prompt="Different ways to add up the prefixes from every peer. Which ones give the same total?",
            note=(
                "<ul><li><code>.items()</code> gives keys and values. <code>.values()</code> gives only the values, here each peer's details.</li>"
                "<li><code>sum(...)</code> adds up a series of numbers.</li>"
                "<li><code>x += n</code> means <code>x = x + n</code>.</li>"
                "<li><code>len(d)</code> counts the keys in a dict.</li></ul>"
            ),
            setup='peers = {"10.0.0.1": {"prefixReceived": 120}, "10.0.0.2": {"prefixReceived": 30}}',
            target="total",
            reference="total = 0\nfor ip, info in peers.items():\n    total = total + info[\"prefixReceived\"]",
            variants=[
                Variant(code='total = sum(info["prefixReceived"] for info in peers.values())', same=True,
                        why=".values() skips the keys you don't need, and sum() adds them up."),
                Variant(code='total = 0\nfor info in peers.values():\n    total += info["prefixReceived"]', same=True,
                        why="+= is short for total = total + ..."),
                Variant(code="total = len(peers)", same=False,
                        why="That counts the peers (2), not their prefixes."),
            ],
            when_to_use="Use .items() when you need the key too (like the peer IP). Use .values() when you only need the details.",
        ),
        Code(
            id="core-l06-code",
            prompt="Build <code>down</code>, the list of interface names whose status is down, in order, and set <code>eth1_mtu</code> to Ethernet1's MTU (a number). <code>data</code> already holds the JSON as nested dicts.",
            starter="import json\n\n" + TEXT + "\ndown = []\neth1_mtu = None\n# your code here\n\nprint(down, eth1_mtu)\n",
            solution="import json\n\n" + TEXT + '\ndown = []\nfor name, info in data["interfaces"].items():\n    if info["status"] == "down":\n        down.append(name)\neth1_mtu = data["interfaces"]["Ethernet1"]["mtu"]\n\nprint(down, eth1_mtu)\n',
            checks='check("down", down, ["Ethernet2", "Ethernet3"])\ncheck("eth1_mtu", eth1_mtu, 9214)\n',
            hints=[
                'Everything you need is inside data["interfaces"].',
                'for name, info in data["interfaces"].items(): then if info["status"] == "down":',
                'eth1_mtu = data["interfaces"]["Ethernet1"]["mtu"]',
            ],
        ),
    ],
)
