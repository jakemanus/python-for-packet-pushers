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
            code='data = {"vrfs": {"default": {"peers": {"10.0.0.1": {"peerState": "Active"}}}}}\nprint(data["vrfs"]["default"]["peers"]["10.0.0.1"]["peerState"])',
            options=["Active", "10.0.0.1", "default", "KeyError"],
            answer=0,
        ),
        Reorder(
            id="core-l06-reorder",
            prompt="Put the lines in order to list the BGP peers that aren't Established.",
            setup='data = {"vrfs": {"default": {"peers": {"10.0.0.1": {"peerState": "Established"}, "10.0.0.2": {"peerState": "Active"}}}}}',
            lines=[
                'peers = data["vrfs"]["default"]["peers"]',
                "stuck = []",
                "for ip, info in peers.items():",
                '    if info["peerState"] != "Established":',
                "        stuck.append(ip)",
            ],
        ),
        AnotherWay(
            id="core-l06-another",
            prompt="Three ways to count prefixes from every peer. Which ones give the same total?",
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
            prompt="Build <code>down</code>, the list of interface names whose status is down, and set <code>eth1_mtu</code> to Ethernet1's MTU.",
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
