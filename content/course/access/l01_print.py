"""Lesson 1: print, variables and f-strings. Migrated from CoreWeave-Prep lessons.py lesson 1."""
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, Reorder, SpotBug, TapFill, Variant

LESSON = Lesson(
    id="acc-l01",
    title="Print and variables",
    minutes=5,
    steps=[
        Explain(
            id="acc-l01-explain",
            body=(
                "<p>A Python program is a list of lines that run top to bottom, like pasting a config into a switch.</p>"
                "<p><code>name = value</code> stores a value under a name, like <code>hostname leaf1</code>. "
                "<code>print(...)</code> shows it. Text goes in quotes (a <b>string</b>); numbers don't.</p>"
                "<p>Put <code>f</code> before the quotes and you can drop variables into text with <code>{curly braces}</code>. "
                "That's an <b>f-string</b>.</p>"
            ),
            example=(
                'hostname = "leaf1"\n'
                "port_count = 48\n"
                "print(hostname)\n"
                'print(f"{hostname} has {port_count} ports")\n'
            ),
        ),
        Predict(
            id="acc-l01-predict",
            prompt="What does this print?",
            note="<p>An <b>f-string</b> has an <code>f</code> before the quotes. Each <code>{name}</code> inside it is swapped for that variable's value. Without the <code>f</code>, the braces print as they are.</p>",
            code='device = "spine1"\nprint(f"{device} is up")',
            options=["spine1 is up", "{device} is up", "device is up"],
            answer=0,
        ),
        TapFill(
            id="acc-l01-tap",
            prompt="Fill the blanks so it prints: leaf2 uses VLAN 20. Take both values from the variables, don't type them in.",
            note="<p>With an <code>f</code> before the quotes, <code>{name}</code> is swapped for the value stored in <code>name</code>. Without the braces, a word prints as plain text. An <code>r</code> before the quotes leaves braces alone.</p>",
            code='name = "leaf2"\nvlan = 20\nprint({0}"{name} uses VLAN {1}")',
            tokens=["f", "{vlan}", "vlan", "r", "{name}"],
            answer=["f", "{vlan}"],
        ),
        Reorder(
            id="acc-l01-reorder",
            prompt="Put the lines in order so it prints: neighbor 10.1.1.2 remote-as 65001",
            note="<p>Python runs lines from top to bottom. A variable has to be set before a line can use it.</p>",
            lines=['asn = 65001', 'peer = "10.1.1.2"', 'print(f"neighbor {peer} remote-as {asn}")'],
        ),
        AnotherWay(
            id="acc-l01-another",
            prompt="Same result, different style. Which ones build the same msg?",
            note=(
                "<ul><li>Quotes make a string (text). No quotes makes a number: <code>asn = 65001</code> is an <b>integer</b>, <code>asn = \"65001\"</code> would be a string.</li>"
                "<li>An f-string turns every value into text for you.</li>"
                "<li><code>+</code> joins a string to another string only. A string <code>+</code> a number crashes with a TypeError.</li>"
                "<li><code>str(x)</code> turns a number into a string.</li>"
                "<li><code>\"{} and {}\".format(a, b)</code> puts <code>a</code> in the first <code>{}</code> and <code>b</code> in the second, numbers included.</li></ul>"
            ),
            setup='device = "spine2"\nasn = 65001',
            target="msg",
            reference='msg = f"{device} uses AS{asn}"',
            variants=[
                Variant(code='msg = device + " uses AS" + str(asn)', same=True,
                        why="Joining with + works, but numbers need str() first."),
                Variant(code='msg = "{} uses AS{}".format(device, asn)', same=True,
                        why=".format() is the older style you'll see in a lot of scripts."),
                Variant(code='msg = device + " uses AS" + asn', same=False,
                        why="TypeError: you can't add a string and a number."),
            ],
            when_to_use="Prefer f-strings: they're the easiest to read. Recognise the other two when you meet them in older code.",
        ),
        SpotBug(
            id="acc-l01-bug",
            prompt="This should print: Et1 is in VLAN 10. Instead it prints: {port} is in VLAN {vlan}. Tap the broken line.",
            note="<p><code>{name}</code> is only swapped for the variable's value inside an f-string, which has an <code>f</code> before the quotes.</p>",
            code='port = "Et1"\nvlan = 10\nprint("{port} is in VLAN {vlan}")',
            bug_line=2,
            fixed_line='print(f"{port} is in VLAN {vlan}")',
            explanation="Without the f, Python prints the braces as plain text.",
        ),
        Code(
            id="acc-l01-code",
            prompt=(
                "Make <code>msg</code> equal <code>\"spine2 uses AS65001\"</code>, built with an f-string from "
                "<code>device</code> and <code>asn</code>. Don't type spine2 or 65001 yourself."
            ),
            starter='device = "spine2"\nasn = 65001\n\nmsg = None   # replace None with an f-string\n\nprint(msg)\n',
            solution='device = "spine2"\nasn = 65001\n\nmsg = f"{device} uses AS{asn}"\n\nprint(msg)\n',
            checks='check("msg is right", msg, "spine2 uses AS65001")\n',
            hints=[
                "Start with f and quotes: msg = f\"...\"",
                "Inside the quotes, put each variable in curly braces: {device}",
                'Look closely at the space: it\'s AS{asn}, not AS {asn}. msg = f"{device} uses AS{asn}"',
            ],
            alternatives=[
                'device = "spine2"\nasn = 65001\n\nmsg = "{} uses AS{}".format(device, asn)\n\nprint(msg)\n',
            ],
        ),
    ],
)
