"""Distribution lesson 2: dictionaries. Migrated from CoreWeave-Prep lessons.py lesson 7."""
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, SpotBug, TapFill, Variant

LESSON = Lesson(
    id="dist-l02",
    title="Look things up by name",
    minutes=7,
    steps=[
        Explain(
            id="dist-l02-explain",
            body=(
                "<p>A <b>dictionary</b> (dict) maps a key to a value, exactly like a MAC table maps a MAC to a port. "
                "Curly braces, <code>key: value</code> pairs.</p>"
                "<ul><li><code>table[\"aa:bb...\"]</code> looks a key up. If the key isn't there you get a <code>KeyError</code>.</li>"
                "<li><code>table.get(key, \"unknown\")</code> looks it up safely, giving <code>\"unknown\"</code> when it's missing.</li>"
                "<li><code>table[key] = value</code> adds or overwrites an entry.</li>"
                "<li><code>for key, value in table.items():</code> loops over every pair.</li></ul>"
                "<p>Scripts often build \"a list of dicts\", one per interface, like <code>{\"port\": \"Et3\", \"status\": \"notconnect\"}</code>. "
                "That's just a dict per row, appended to a list.</p>"
            ),
            example=(
                'mac_table = {"aa:bb:cc:00:00:01": "Et3", "aa:bb:cc:00:00:02": "Et5"}\n'
                'print(mac_table["aa:bb:cc:00:00:01"])\n'
                'mac_table["aa:bb:cc:00:00:03"] = "Et7"\n'
                "print(len(mac_table))\n"
                'print(mac_table.get("ff:ff:ff:ff:ff:ff", "unknown"))\n'
                "for mac, port in mac_table.items():\n"
                '    print(mac, "is on", port)\n'
            ),
        ),
        Predict(
            id="dist-l02-predict",
            prompt="What does this print?",
            note="<p><code>d[key] = value</code> adds the key if it's new, or replaces its value if it's already there. <code>len(d)</code> counts the keys.</p>",
            code='vlans = {"Et1": 10, "Et2": 20}\nvlans["Et1"] = 30\nprint(vlans["Et1"], len(vlans))',
            options=["30 2", "10 2", "30 3", "10 3"],
            answer=0,
        ),
        TapFill(
            id="dist-l02-tap",
            prompt="Fill the blanks so it prints each port with its VLAN: Et1 10, then Et2 20",
            note=(
                "<ul><li><code>.items()</code> gives each key with its value.</li>"
                "<li><code>.keys()</code> gives only the keys.</li>"
                "<li><code>.get(key)</code> looks up one key.</li></ul>"
            ),
            code='port_vlan = {"Et1": "10", "Et2": "20"}\nfor port, vlan in port_vlan.{0}():\n    print(port, {1})',
            tokens=["items", "keys", "vlan", "port_vlan", "get"],
            answer=["items", "vlan"],
        ),
        SpotBug(
            id="dist-l02-bug",
            prompt="The MAC looked up here isn't in the table. This should print unknown, but it crashes with a KeyError. Tap the broken line.",
            note="<p><code>d[key]</code> raises a <code>KeyError</code> when the key isn't in the dict. <code>d.get(key, default)</code> gives back the default instead.</p>",
            code='mac_table = {"aa:bb:cc:00:00:01": "Et3"}\nport = mac_table["ff:ff:ff:ff:ff:ff"]\nprint(port)',
            bug_line=1,
            fixed_line='port = mac_table.get("ff:ff:ff:ff:ff:ff", "unknown")',
            explanation="Square brackets crash on a missing key. .get() takes a default to use instead.",
        ),
        AnotherWay(
            id="dist-l02-another",
            prompt="Different ways to look up a MAC that might be missing. Which ones give the same port?",
            note=(
                "<ul><li><code>d.get(key, x)</code> gives <code>x</code> when the key is missing. <code>d.get(key)</code> with no second value gives <code>None</code>.</li>"
                "<li><code>key in d</code> is True when the dict has that key.</li>"
                "<li><code>d[key]</code> raises a <code>KeyError</code> when the key is missing, and <code>except KeyError</code> catches it.</li></ul>"
            ),
            setup='mac_table = {"aa:bb:cc:00:00:01": "Et3"}\nmac = "ff:ff:ff:ff:ff:ff"',
            target="port",
            reference='port = mac_table.get(mac, "unknown")',
            variants=[
                Variant(code='if mac in mac_table:\n    port = mac_table[mac]\nelse:\n    port = "unknown"', same=True,
                        why="Check with in first, then use square brackets. Longer, but very clear."),
                Variant(code='try:\n    port = mac_table[mac]\nexcept KeyError:\n    port = "unknown"', same=True,
                        why="Try it and catch the KeyError. Handy when a missing key really is unusual."),
                Variant(code="port = mac_table.get(mac)", same=False,
                        why="With no default, .get() gives None, not \"unknown\"."),
            ],
            when_to_use="Use .get() with a default for a simple lookup. Use an if/in check when a missing key needs more than one line of handling.",
        ),
        Code(
            id="dist-l02-code",
            prompt=(
                "Each line of <code>text</code> is a port, then its VLAN. Build the dict <code>port_vlan</code> mapping each port to its VLAN (keep the VLAN as text). "
                "Then set <code>vlan_of_et2</code> by looking Et2 up in your dict."
            ),
            starter='text = """Et1 10\nEt2 20\nEt3 10"""\n\nport_vlan = {}\n# loop and fill the dict\n\nvlan_of_et2 = None\n\nprint(port_vlan)\nprint(vlan_of_et2)\n',
            solution='text = """Et1 10\nEt2 20\nEt3 10"""\n\nport_vlan = {}\nfor line in text.splitlines():\n    port, vlan = line.split()\n    port_vlan[port] = vlan\n\nvlan_of_et2 = port_vlan["Et2"]\n\nprint(port_vlan)\nprint(vlan_of_et2)\n',
            checks='check("port_vlan", port_vlan, {"Et1": "10", "Et2": "20", "Et3": "10"})\ncheck("vlan_of_et2", vlan_of_et2, "20")\n',
            hints=[
                "Loop over text.splitlines() and unpack: port, vlan = line.split()",
                "Store each pair with port_vlan[port] = vlan",
                'After the loop: vlan_of_et2 = port_vlan["Et2"]',
            ],
            alternatives=[
                'text = """Et1 10\nEt2 20\nEt3 10"""\n\nport_vlan = dict(line.split() for line in text.splitlines())\nvlan_of_et2 = port_vlan.get("Et2")\n\nprint(port_vlan)\nprint(vlan_of_et2)\n',
            ],
        ),
    ],
)
