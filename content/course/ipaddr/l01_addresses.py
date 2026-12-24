"""IP addresses lesson 1: ip_address. Checking, sorting and doing maths with single addresses."""
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, SpotBug, TapFill, Variant
from pfpp.text import rules

ADDR = '<code>ipaddress.ip_address(text)</code> turns text into an address, and raises a <code>ValueError</code> if it isn\'t a valid one.'

SORT_STARTER = '''import ipaddress

entries = ["10.0.0.10", "10.0.0.300", "10.0.0.2", "leaf1", "10.0.0.1"]

good = []
bad = []
# your loop here

print(good)
print(bad)
'''
SORT_LOOP = '''for text in entries:
    try:
        ipaddress.ip_address(text)
    except ValueError:
        bad.append(text)
        continue
    good.append(text)
good.sort(key=ipaddress.ip_address)
'''

LESSON = Lesson(
    id="ipaddress-l01",
    title="Let Python check the address",
    minutes=8,
    steps=[
        Explain(
            id="ipaddress-l01-explain",
            body=(
                "<p>An IP address in a script starts out as plain text, and text can be anything: <code>10.0.0.300</code>, a typo, a hostname. "
                "The <code>ipaddress</code> module comes with Python and knows the real rules.</p>"
                "<ul><li><code>ipaddress.ip_address(\"10.0.0.1\")</code> gives an <b>address</b> you can work with. It handles IPv6 too.</li>"
                "<li>If the text isn't a valid address it raises a <code>ValueError</code>, so <code>try</code> / <code>except ValueError:</code> "
                "is your check.</li>"
                "<li><code>str(addr)</code> turns it back into text.</li></ul>"
            ),
            example=(
                "import ipaddress\n\n"
                'for text in ["10.0.0.1", "10.0.0.300", "2001:db8::1"]:\n'
                "    try:\n"
                "        addr = ipaddress.ip_address(text)\n"
                '        print(addr, "is IPv" + str(addr.version))\n'
                "    except ValueError:\n"
                '        print(text, "is not an IP address")\n'
            ),
        ),
        Predict(
            id="ipaddress-l01-predict",
            prompt="What does this print?",
            note=rules(
                ADDR,
                "Each of the four numbers in an IPv4 address goes from 0 to 255.",
                "When a line in <code>try</code> raises an error, Python skips the rest of the <code>try</code> and runs the matching <code>except</code>.",
            ),
            code='import ipaddress\ntry:\n    ipaddress.ip_address("10.1.256.1")\n    print("valid")\nexcept ValueError:\n    print("not valid")',
            options=["not valid", "valid", "valid not valid"],
            answer=0,
        ),
        TapFill(
            id="ipaddress-l01-tap",
            prompt="Fill the blanks so it skips the entry that isn't an address and prints 10.0.0.1, then 10.0.0.2",
            note=rules(
                ADDR,
                "<code>KeyError</code> is for a missing dict key.",
                "<code>continue</code> skips to the next item in the loop. <code>break</code> stops the whole loop.",
            ),
            code='import ipaddress\nfor text in ["10.0.0.1", "leaf1", "10.0.0.2"]:\n    try:\n        addr = ipaddress.ip_address(text)\n    except {0}:\n        {1}\n    print(addr)',
            tokens=["ValueError", "KeyError", "continue", "break"],
            answer=["ValueError", "continue"],
        ),
        Explain(
            id="ipaddress-l01-explain-order",
            body=(
                "<p>Real addresses also compare and count properly. As <b>text</b>, <code>\"10.0.0.10\"</code> sorts before "
                "<code>\"10.0.0.2\"</code>, because text is compared one character at a time and 1 comes before 2.</p>"
                "<ul><li>As <b>addresses</b>, 10.0.0.2 comes first, as you'd expect.</li>"
                "<li><code>addr + 1</code> is the next address.</li>"
                "<li><code>sorted(texts, key=ipaddress.ip_address)</code> keeps your text but sorts it in address order. "
                "<code>key</code> says what to compare for each item.</li></ul>"
            ),
            example=(
                "import ipaddress\n\n"
                'texts = ["10.0.0.10", "10.0.0.2"]\n'
                "print(sorted(texts))\n"
                "print(sorted(texts, key=ipaddress.ip_address))\n"
                'print(ipaddress.ip_address("10.0.0.255") + 1)\n'
            ),
        ),
        SpotBug(
            id="ipaddress-l01-bug",
            prompt=(
                "This should print the lowest address, 10.0.0.9. It prints 10.0.0.12 instead. Tap the broken line."
            ),
            note=rules(
                "<code>min()</code> gives the smallest item. Text is compared one character at a time, so <code>\"12\"</code> is smaller than <code>\"9\"</code>.",
                "<code>key=...</code> tells <code>min()</code> what to compare. <code>ipaddress.ip_address</code> compares as real addresses.",
            ),
            code='import ipaddress\npeers = ["10.0.0.12", "10.0.0.9", "10.0.0.30"]\nlowest = min(peers)\nprint(lowest)',
            bug_line=2,
            fixed_line="lowest = min(peers, key=ipaddress.ip_address)",
            explanation="The peers are text, so 10.0.0.12 counts as smaller. Compare them as addresses instead.",
        ),
        AnotherWay(
            id="ipaddress-l01-another",
            prompt="Different ways to work out the address after this one. Which ones give the same peer text?",
            note=rules(
                "Adding 1 to an address gives the next address. <code>str()</code> turns an address back into text.",
                "<code>f\"{x}\"</code> also turns <code>x</code> into text.",
                "An address and a piece of text are never equal, even when they look the same.",
            ),
            setup='import ipaddress\nlocal = "10.0.0.0"',
            target="peer",
            reference="peer = str(ipaddress.ip_address(local) + 1)",
            variants=[
                Variant(code='addr = ipaddress.ip_address(local)\nnext_addr = addr + 1\npeer = f"{next_addr}"', same=True,
                        why="The same steps on separate lines, with an f-string making the text."),
                Variant(code="peer = ipaddress.ip_address(local) + 1", same=False,
                        why="This is an address, not text. It prints the same but isn't equal to \"10.0.0.1\"."),
                Variant(code='peer = local + "1"', same=False,
                        why="Joining text just adds a character: 10.0.0.01."),
            ],
            when_to_use="Keep addresses as addresses while you work, and turn them into text at the end, when you print or save them.",
        ),
        Code(
            id="ipaddress-l01-code",
            prompt=(
                "Sort <code>entries</code> into two lists of text. <code>good</code> holds the valid addresses, <b>lowest address first</b>: "
                "<code>[\"10.0.0.1\", \"10.0.0.2\", \"10.0.0.10\"]</code>. <code>bad</code> holds everything else, in its original order."
            ),
            note=rules(
                ADDR,
                "<code>good.sort(key=ipaddress.ip_address)</code> sorts the list itself, comparing the items as addresses.",
            ),
            starter=SORT_STARTER,
            solution=SORT_STARTER.replace("# your loop here\n", SORT_LOOP),
            checks='check("good", good, ["10.0.0.1", "10.0.0.2", "10.0.0.10"])\ncheck("bad", bad, ["10.0.0.300", "leaf1"])\n',
            hints=[
                "Loop over entries. Try to make each one an address, and catch ValueError for the bad ones.",
                "try: ipaddress.ip_address(text) / except ValueError: bad.append(text) and continue. Then good.append(text).",
                "After the loop, not inside it: good.sort(key=ipaddress.ip_address)",
            ],
        ),
    ],
)
