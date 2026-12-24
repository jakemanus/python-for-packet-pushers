"""Regex lesson 2: capture groups, numbered and named."""
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, Reorder, SpotBug, TapFill, Variant

LESSON = Lesson(
    id="regex-l02",
    title="Capture just the part you need",
    minutes=9,
    steps=[
        Explain(
            id="regex-l02-explain",
            body=(
                "<p>Often you match a whole phrase but only want one piece of it. Put <b>parentheses</b> around the piece to capture it.</p>"
                "<ul><li><code>m.group(1)</code> is what the first pair of parentheses caught, <code>m.group(2)</code> the second.</li>"
                "<li><code>m.group()</code> with nothing inside is still the whole match.</li>"
                "<li><code>m.groups()</code> gives all the captured pieces together, ready to unpack.</li></ul>"
                "<p>Everything you capture is <b>text</b>. Use <code>int()</code> before doing maths with it.</p>"
            ),
            example=(
                "import re\n\n"
                'line = "neighbor 10.0.0.1 remote-as 65001"\n'
                'm = re.search(r"neighbor (\\S+) remote-as (\\d+)", line)\n'
                "print(m.group(1))\n"
                "print(m.group(2))\n"
                "print(m.groups())\n"
            ),
        ),
        Predict(
            id="regex-l02-predict",
            prompt="What does this print?",
            note=(
                "<ul><li><code>re.search(pattern, text)</code> finds the first place the pattern fits, or gives <code>None</code>.</li>"
                "<li><code>\\d+</code> is one or more digits.</li>"
                "<li><code>m.group()</code> is the whole match. <code>m.group(1)</code> is only what the first pair of parentheses matched, <code>m.group(2)</code> the second.</li></ul>"
            ),
            code='import re\nline = "   mtu 9214"\nm = re.search(r"mtu (\\d+)", line)\nprint(m.group(1))',
            options=["9214", "mtu 9214", "mtu", "None"],
            answer=0,
        ),
        TapFill(
            id="regex-l02-tap",
            prompt="Fill the blanks so vlan ends up as the number 120, not the text \"120\".",
            note=(
                "<ul><li>Parentheses capture part of the match: <code>m.group(1)</code> is what the first pair caught. Without parentheses there is no group 1.</li>"
                "<li><code>\\d+</code> is one or more digits.</li>"
                "<li><code>int()</code> turns text into a number, and <code>str()</code> turns a number into text. <code>+ 1</code> only works on a number.</li></ul>"
            ),
            code='import re\nline = "switchport access vlan 120"\nm = re.search(r"vlan {0}", line)\nvlan = {1}(m.group({2}))\nprint(vlan + 1)',
            tokens=["(\\d+)", "\\d+", "int", "str", "1", "2"],
            answer=["(\\d+)", "int", "1"],
        ),
        SpotBug(
            id="regex-l02-bug",
            prompt=(
                "This should print the interface and then its state: Et5 down. It prints \"Interface Et5 is down down\" instead. "
                "Tap the broken line."
            ),
            note=(
                "<ul><li><code>m.group()</code> is the whole text that matched.</li>"
                "<li><code>m.group(1)</code> is only what the first pair of parentheses matched, <code>m.group(2)</code> the second.</li>"
                "<li><code>\\S+</code> is one or more characters that aren't spaces.</li></ul>"
            ),
            code='import re\nline = "Interface Et5 is down"\nm = re.search(r"Interface (\\S+) is (\\S+)", line)\nport = m.group()\nstate = m.group(2)\nprint(port, state)',
            bug_line=3,
            fixed_line="port = m.group(1)",
            explanation="group() with no number is the whole match. The port is what the first parentheses caught, so it's group(1).",
        ),
        Explain(
            id="regex-l02-explain-named",
            body=(
                "<p>With several groups, counting them gets error-prone. Give each one a name with <code>(?P&lt;name&gt;...)</code>, "
                "then read it with <code>m[\"name\"]</code> or <code>m.group(\"name\")</code>.</p>"
                "<p><code>m.groupdict()</code> turns all the named groups into a dict, which is exactly the row you'd build by hand.</p>"
            ),
            example=(
                "import re\n\n"
                'line = "neighbor 10.0.0.1 remote-as 65001"\n'
                'm = re.search(r"neighbor (?P<ip>\\S+) remote-as (?P<asn>\\d+)", line)\n'
                'print(m["ip"])\n'
                "print(m.groupdict())\n"
            ),
        ),
        Reorder(
            id="regex-l02-reorder",
            prompt="Put the lines in order so this prints: 10.0.0.1 is in AS 65001",
            note=(
                "<ul><li><code>re.search(pattern, text)</code> finds the first place the pattern fits, or gives <code>None</code>.</li>"
                "<li><code>m.groups()</code> gives all the captured pieces, so <code>ip, asn = m.groups()</code> puts the first in <code>ip</code> and the second in <code>asn</code>.</li>"
                "<li><code>if m:</code> is true when there was a match, and false for <code>None</code>.</li></ul>"
            ),
            lines=[
                "import re",
                'line = "neighbor 10.0.0.1 remote-as 65001"',
                'm = re.search(r"neighbor (\\S+) remote-as (\\d+)", line)',
                "if m:",
                "    ip, asn = m.groups()",
                '    print(ip, "is in AS", asn)',
            ],
        ),
        AnotherWay(
            id="regex-l02-another",
            prompt="Different ways to read the neighbor's IP from this line. Which ones give the same ip?",
            note=(
                "<ul><li><code>\\S+</code> is one or more characters that aren't spaces.</li>"
                "<li><code>m.group()</code> is the whole text that matched.</li>"
                "<li><code>m.group(1)</code> is only what the first pair of parentheses matched, <code>m.group(2)</code> the second.</li>"
                "<li><code>(?P&lt;ip&gt;...)</code> is a pair of parentheses with a name, here <code>ip</code>. Read it with <code>m[\"ip\"]</code>.</li>"
                "<li><code>.split()</code> makes a list of the words, and <code>[1]</code> is the second one.</li></ul>"
            ),
            setup='import re\nline = "neighbor 10.0.0.1 remote-as 65001"',
            target="ip",
            reference='m = re.search(r"neighbor (\\S+)", line)\nip = m.group(1)',
            variants=[
                Variant(code='m = re.search(r"neighbor (?P<ip>\\S+)", line)\nip = m["ip"]', same=True,
                        why="The same group with a name instead of a number."),
                Variant(code='m = re.search(r"neighbor \\S+", line)\nip = m.group()', same=False,
                        why="No parentheses, so you get the whole match: neighbor 10.0.0.1."),
                Variant(code="ip = line.split()[1]", same=True,
                        why="The IP is the second word of this line, so split() works too."),
            ],
            when_to_use="Numbers are fine for one or two groups. Switch to names once there are three, because the pattern then explains itself.",
        ),
        Code(
            id="regex-l02-code",
            prompt=(
                "Build <code>peers</code>: a dict from each neighbor's IP (text) to its AS number (an <b>int</b>), "
                "using only the <code>remote-as</code> lines of <code>config</code>. "
                "The result should look like <code>{\"10.0.0.1\": 65001, ...}</code>."
            ),
            note=(
                "<ul><li><code>\\S+</code> is one or more characters that aren't spaces. <code>\\d+</code> is one or more digits.</li>"
                "<li><code>m.group(1)</code> is only what the first pair of parentheses matched, <code>m.group(2)</code> the second.</li>"
                "<li><code>if m:</code> is true when there was a match, and false for <code>None</code>.</li>"
                "<li><code>int()</code> turns text into a number.</li></ul>"
            ),
            starter='import re\n\nconfig = """router bgp 65100\n   router-id 10.255.0.1\n   neighbor 10.0.0.1 remote-as 65001\n   neighbor 10.0.0.1 description spine1\n   neighbor 10.0.0.3 remote-as 65002\n   neighbor 10.0.0.3 description spine2"""\n\npeers = {}\n# your loop here\n\nprint(peers)\n',
            solution='import re\n\nconfig = """router bgp 65100\n   router-id 10.255.0.1\n   neighbor 10.0.0.1 remote-as 65001\n   neighbor 10.0.0.1 description spine1\n   neighbor 10.0.0.3 remote-as 65002\n   neighbor 10.0.0.3 description spine2"""\n\npeers = {}\nfor line in config.splitlines():\n    m = re.search(r"neighbor (\\S+) remote-as (\\d+)", line)\n    if m:\n        peers[m.group(1)] = int(m.group(2))\n\nprint(peers)\n',
            checks='check("peers", peers, {"10.0.0.1": 65001, "10.0.0.3": 65002})\n',
            hints=[
                "Search each line for: neighbor, something, remote-as, a number. Capture the something and the number.",
                'm = re.search(r"neighbor (\\S+) remote-as (\\d+)", line)',
                "if m: peers[m.group(1)] = int(m.group(2))",
            ],
            alternatives=[
                'import re\n\nconfig = """router bgp 65100\n   router-id 10.255.0.1\n   neighbor 10.0.0.1 remote-as 65001\n   neighbor 10.0.0.1 description spine1\n   neighbor 10.0.0.3 remote-as 65002\n   neighbor 10.0.0.3 description spine2"""\n\npeers = {}\nfor line in config.splitlines():\n    m = re.search(r"neighbor (?P<ip>\\S+) remote-as (?P<asn>\\d+)", line)\n    if m:\n        peers[m["ip"]] = int(m["asn"])\n\nprint(peers)\n',
            ],
        ),
    ],
)
