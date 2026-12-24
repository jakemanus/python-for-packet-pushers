"""Regex lesson 3: every match in a block of text with findall and finditer."""
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, SpotBug, TapFill, Variant

LESSON = Lesson(
    id="regex-l03",
    title="Find every match at once",
    minutes=8,
    steps=[
        Explain(
            id="regex-l03-explain",
            body=(
                "<p><code>re.search</code> stops at the first match. <code>re.findall(pattern, text)</code> keeps going and returns a "
                "<b>list</b> of them all, even across many lines. No loop needed.</p>"
                "<p>What's in the list depends on how many parentheses the pattern has:</p>"
                "<ul><li><b>none:</b> the whole of each match</li>"
                "<li><b>one pair:</b> just the captured piece</li>"
                "<li><b>two or more:</b> a tuple of the pieces, for each match</li></ul>"
                "<p>If nothing matches you get an empty list, not <code>None</code>, so there's nothing to crash on.</p>"
            ),
            example=(
                "import re\n\n"
                'text = """vlan 10 name users\nvlan 20 name voice"""\n'
                'print(re.findall(r"vlan \\d+", text))\n'
                'print(re.findall(r"vlan (\\d+)", text))\n'
                'print(re.findall(r"vlan (\\d+) name (\\S+)", text))\n'
            ),
        ),
        Predict(
            id="regex-l03-predict",
            prompt="What does this print?",
            note=(
                "<ul><li><code>re.findall(pattern, text)</code> gives a list of every match, as text. If the pattern has one pair of parentheses, you get only what's inside them.</li>"
                "<li><code>\\d+</code> is one or more digits.</li></ul>"
            ),
            code='import re\ntext = "Et1 up, Et2 down, Et7 up"\nprint(re.findall(r"Et(\\d+)", text))',
            options=["['1', '2', '7']", "['Et1', 'Et2', 'Et7']", "[1, 2, 7]", "['1']"],
            answer=0,
        ),
        Predict(
            id="regex-l03-predict-empty",
            prompt="There is no Po (port-channel) in this text. What does this print?",
            note=(
                "<ul><li><code>re.findall(pattern, text)</code> always gives a list of every match, however many there are.</li>"
                "<li><code>\\d+</code> is one or more digits.</li></ul>"
            ),
            code='import re\ntext = "Et1 up, Et2 down"\nprint(re.findall(r"Po\\d+", text))',
            options=["[]", "None", "['']", "AttributeError"],
            answer=0,
        ),
        TapFill(
            id="regex-l03-tap",
            prompt="Fill the blanks so this prints 10 users, then 20 voice.",
            note=(
                "<ul><li><code>re.search</code> gives one match object. <code>re.findall</code> gives a list.</li>"
                "<li>With two pairs of parentheses, each item in the findall list is a pair, such as <code>(\"10\", \"users\")</code>.</li>"
                "<li><code>\\d+</code> is one or more digits. <code>\\S+</code> is one or more characters that aren't spaces.</li><li>In the text, <code>\\n</code> is a line break.</li></ul>"
            ),
            code='import re\ntext = "vlan 10 name users\\nvlan 20 name voice"\nfor vlan, name in re.{0}(r"vlan (\\d+) name {1}", text):\n    print(vlan, name)',
            tokens=["findall", "search", "(\\S+)", "\\S+", "(\\d+)"],
            answer=["findall", "(\\S+)"],
        ),
        SpotBug(
            id="regex-l03-bug",
            prompt=(
                "This should print 140, the total of the two error counts. It crashes on one line with a TypeError. "
                "Tap the broken line."
            ),
            note=(
                "<ul><li><code>re.findall(pattern, text)</code> gives a list of every match, as text. If the pattern has one pair of parentheses, you get only what's inside them.</li>"
                "<li><code>sum()</code> adds up numbers. It can't add text.</li>"
                "<li><code>int()</code> turns text into a number.</li><li>In the text, <code>\\n</code> is a line break.</li></ul>"
            ),
            code='import re\ntext = "Et1 errors 100\\nEt2 errors 40"\ncounts = re.findall(r"errors (\\d+)", text)\ntotal = sum(counts)\nprint(total)',
            bug_line=3,
            fixed_line="total = sum(int(c) for c in counts)",
            explanation="findall returns text: ['100', '40']. Convert each one with int() before adding.",
        ),
        AnotherWay(
            id="regex-l03-another",
            prompt="Different ways to collect the VLAN numbers from this text. Which ones give the same vlans list?",
            note=(
                "<ul><li><code>re.findall(pattern, text)</code> gives a list of every match, as text. If the pattern has one pair of parentheses, you get only what's inside them.</li>"
                "<li><code>re.finditer</code> goes through every match as an object. <code>m.group(1)</code> is what its first parentheses matched.</li>"
                "<li><code>re.search</code> finds only the first match. <code>.groups()</code> gives a tuple of its captured pieces, like <code>(\"a\",)</code>.</li>"
                "<li>A list and a tuple are never equal.</li><li>In the text, <code>\\n</code> is a line break.</li></ul>"
            ),
            setup='import re\ntext = "vlan 10 name users\\nvlan 20 name voice"',
            target="vlans",
            reference='vlans = re.findall(r"vlan (\\d+)", text)',
            variants=[
                Variant(code='vlans = []\nfor line in text.splitlines():\n    vlans.append(line.split()[1])', same=True,
                        why="The loop you already know. The number is the second word on each line."),
                Variant(code='vlans = [m.group(1) for m in re.finditer(r"vlan (\\d+)", text)]', same=True,
                        why="finditer hands you a match object each time, so you use .group(1) yourself."),
                Variant(code='vlans = re.search(r"vlan (\\d+)", text).groups()', same=False,
                        why="search only finds the first one, and groups() gives a tuple: ('10',)."),
            ],
            when_to_use="findall is the shortest when you want plain values. Use finditer when you want named groups for each match.",
        ),
        Code(
            id="regex-l03-code",
            prompt=(
                "<code>output</code> is part of <code>show interfaces</code>. Build <code>errors</code>: a dict from each interface name to its "
                "number of input errors as an <b>int</b>. The interface is the first word of its block, and its error count is on the line below it. "
                "The result should look like <code>{\"Ethernet1\": 0, ...}</code>."
            ),
            note=(
                "<ul><li>With two pairs of parentheses, <code>re.findall</code> gives a list of pairs you can loop over: <code>for name, count in re.findall(...):</code></li>"
                "<li><code>\\S+</code> is one or more characters that aren't spaces. <code>\\d+</code> is one or more digits.</li>"
                "<li><code>\\n</code> in a pattern matches a line break, so one pattern can span two lines.</li>"
                "<li><code>int()</code> turns text into a number.</li></ul>"
            ),
            starter='import re\n\noutput = """Ethernet1 is up\n  0 input errors, 0 CRC\nEthernet2 is up\n  318 input errors, 300 CRC\nEthernet3 is down\n  7 input errors, 0 CRC"""\n\nerrors = {}\n# your code here\n\nprint(errors)\n',
            solution='import re\n\noutput = """Ethernet1 is up\n  0 input errors, 0 CRC\nEthernet2 is up\n  318 input errors, 300 CRC\nEthernet3 is down\n  7 input errors, 0 CRC"""\n\nerrors = {}\nfor name, count in re.findall(r"(\\S+) is \\S+\\n  (\\d+) input errors", output):\n    errors[name] = int(count)\n\nprint(errors)\n',
            checks='check("errors", errors, {"Ethernet1": 0, "Ethernet2": 318, "Ethernet3": 7})\n',
            hints=[
                "Capture two things: the name before \" is \", and the number before \" input errors\".",
                'The first line fits (\\S+) is \\S+ then \\n and two spaces, then (\\d+) input errors',
                'for name, count in re.findall(r"(\\S+) is \\S+\\n  (\\d+) input errors", output): errors[name] = int(count)',
            ],
            alternatives=[
                'import re\n\noutput = """Ethernet1 is up\n  0 input errors, 0 CRC\nEthernet2 is up\n  318 input errors, 300 CRC\nEthernet3 is down\n  7 input errors, 0 CRC"""\n\nerrors = {}\ncurrent = None\nfor line in output.splitlines():\n    if " is " in line:\n        current = line.split()[0]\n    elif "input errors" in line:\n        errors[current] = int(line.split()[0])\n\nprint(errors)\n',
            ],
        ),
    ],
)
