"""Regex lesson 4: matching exactly. Anchors, escaped dots, choices, sets and counts."""
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, SpotBug, TapFill, Variant

LESSON = Lesson(
    id="regex-l04",
    title="Match exactly what you mean",
    minutes=10,
    steps=[
        Explain(
            id="regex-l04-explain",
            body=(
                "<p>A loose pattern matches too much. Looking for <code>Et1</code> also finds the start of <code>Et10</code>. "
                "These pin a pattern down:</p>"
                "<ul><li><code>^</code> is the start of the text and <code>$</code> is the end.</li>"
                "<li><code>\\b</code> is the edge of a word: <code>Et1\\b</code> fits Et1 but not Et10.</li>"
                "<li><code>.</code> matches <b>any</b> one character. For a real dot, write <code>\\.</code></li></ul>"
                "<p><code>re.fullmatch(pattern, text)</code> only succeeds if the <b>whole</b> text fits, "
                "which is what you want when checking a value someone typed.</p>"
                "<p><code>bool()</code> turns the result into True (found) or False (not found).</p>"
            ),
            example=(
                "import re\n\n"
                'print(bool(re.search(r"Et1", "Et10 up")))\n'
                'print(bool(re.search(r"Et1\\b", "Et10 up")))\n'
                'print(bool(re.search(r"^Et1", "uplink on Et1")))\n'
                'print(bool(re.fullmatch(r"\\d+", "100x")))\n'
            ),
        ),
        Predict(
            id="regex-l04-predict",
            prompt="This counts the lines that match the pattern. What does it print?",
            note=(
                "<ul><li><code>\\b</code> matches the edge of a word: the spot between a letter or digit and a space.</li>"
                "<li><code>[l for l in lines if test]</code> keeps the lines that pass the test. <code>len()</code> counts them.</li></ul>"
            ),
            code='import re\nlines = ["Et1 up", "Et10 up", "Et11 down"]\nhits = [l for l in lines if re.search(r"Et1\\b", l)]\nprint(len(hits))',
            options=["1", "2", "3", "0"],
            answer=0,
        ),
        SpotBug(
            id="regex-l04-bug",
            prompt=(
                "This should print only the line for host 10.1.1.1. It also prints the line for host 10.111.1.9. Tap the broken line."
            ),
            note=(
                "<ul><li>In a pattern, <code>.</code> matches any one character. <code>\\.</code> matches only a real dot.</li>"
                "<li><code>re.search</code> looks for the pattern anywhere in the line.</li></ul>"
            ),
            code='import re\nlines = ["host 10.1.1.1 ok", "host 10.111.1.9 ok"]\npattern = r"10.1.1.1"\nfor line in lines:\n    if re.search(pattern, line):\n        print(line)',
            bug_line=2,
            fixed_line='pattern = r"10\\.1\\.1\\.1"',
            explanation="The plain dots match any character, so 10.111.1 fits too: the middle 1s stand in for the dots. Escape each dot.",
        ),
        Explain(
            id="regex-l04-explain-sets",
            body=(
                "<p>Three more building blocks cover most network formats:</p>"
                "<ul><li><code>[0-9a-f]</code> is <b>one</b> character from the set: here a digit or a letter from a to f.</li>"
                "<li><code>{4}</code> means \"exactly 4 of the thing before it\", so <code>[0-9a-f]{4}</code> is four hex characters.</li>"
                "<li><code>up|down</code> is up <b>or</b> down. Wrap it in parentheses when it's part of a longer pattern.</li></ul>"
                "<p>Remember that <code>findall</code> returns only what the parentheses catch, when there are any.</p>"
            ),
            example=(
                "import re\n\n"
                'mac = r"[0-9a-f]{4}\\.[0-9a-f]{4}\\.[0-9a-f]{4}"\n'
                'print(re.findall(mac, "20  001c.73aa.0001  Et5"))\n'
                'print(re.findall(r"Et\\d+ (up|down)", "Et1 up, Et2 testing, Et3 down"))\n'
            ),
        ),
        TapFill(
            id="regex-l04-tap",
            prompt=(
                "A valid site name is the letters dc, then digits, and nothing else. "
                "Fill the blanks so this prints True for dc12, then False for dc12-old."
            ),
            note=(
                "<ul><li><code>re.search</code> finds the pattern anywhere. <code>re.fullmatch</code> needs the whole text to fit.</li>"
                "<li><code>\\d+</code> is one or more digits. <code>\\S+</code> is one or more characters that aren't spaces. "
                "<code>.+</code> is one or more of any character.</li>"
                "<li><code>bool()</code> gives True for a match and False for no match.</li></ul>"
            ),
            code='import re\nfor name in ["dc12", "dc12-old"]:\n    print(bool(re.{0}(r"dc{1}", name)))',
            tokens=["fullmatch", "search", "\\d+", "\\S+", ".+"],
            answer=["fullmatch", "\\d+"],
        ),
        AnotherWay(
            id="regex-l04-another",
            prompt="Different ways to check that the whole value is a number. Which ones give the same ok?",
            note=(
                "<ul><li><code>re.fullmatch</code> needs the whole text to fit. <code>re.search</code> finds the pattern anywhere in it.</li>"
                "<li><code>^</code> is the start of the text and <code>$</code> is the end.</li>"
                "<li><code>.isdigit()</code> is True when every character is a digit.</li></ul>"
            ),
            setup='import re\nvalue = "100x"',
            target="ok",
            reference='ok = bool(re.fullmatch(r"\\d+", value))',
            variants=[
                Variant(code='ok = bool(re.search(r"^\\d+$", value))', same=True,
                        why="^ and $ pin the pattern to both ends, and the x doesn't fit, so this is False too."),
                Variant(code='ok = bool(re.search(r"\\d+", value))', same=False,
                        why="search is happy with the 100 inside 100x, so this gives True."),
                Variant(code="ok = value.isdigit()", same=True,
                        why="The x isn't a digit, so this is False too."),
            ],
            when_to_use="For plain numbers, isdigit() is simplest. For any other format, fullmatch says \"the whole value\" most clearly.",
        ),
        Code(
            id="regex-l04-code",
            prompt=(
                "Finish <code>valid_mac(text)</code> so it <b>returns</b> <code>True</code> only when the whole text is a MAC address in the "
                "<code>001c.73aa.0001</code> style: three groups of four characters with a dot between them, where each character is "
                "0 to 9 or a lowercase a to f. For anything else it returns <code>False</code>."
            ),
            note=(
                "<ul><li><code>[0-9a-f]</code> is one character from 0 to 9 or a to f. <code>{4}</code> after it means exactly four.</li>"
                "<li><code>\\.</code> is a real dot.</li>"
                "<li><code>re.fullmatch(pattern, text)</code> needs the whole text to fit. <code>bool()</code> turns its result into True or False.</li></ul>"
            ),
            starter='import re\n\n\ndef valid_mac(text):\n    # your code here\n    return None\n\n\nprint(valid_mac("001c.73aa.0001"))\nprint(valid_mac("001c.73aa.0001 Et5"))\nprint(valid_mac("001c-73aa-0001"))\n',
            solution='import re\n\n\ndef valid_mac(text):\n    pattern = r"[0-9a-f]{4}\\.[0-9a-f]{4}\\.[0-9a-f]{4}"\n    return bool(re.fullmatch(pattern, text))\n\n\nprint(valid_mac("001c.73aa.0001"))\nprint(valid_mac("001c.73aa.0001 Et5"))\nprint(valid_mac("001c-73aa-0001"))\n',
            checks=(
                'check("a good MAC", valid_mac("001c.73aa.0001"), True)\n'
                'check("extra text after it", valid_mac("001c.73aa.0001 Et5"), False)\n'
                'check("dashes instead of dots", valid_mac("001c-73aa-0001"), False)\n'
                'check("g is not allowed", valid_mac("001g.73aa.0001"), False)\n'
                'check("a group that is too short", valid_mac("01c.73aa.0001"), False)\n'
            ),
            hints=[
                "One group is four characters from 0-9 and a-f: [0-9a-f]{4}",
                "Join three groups with \\. between them, and use re.fullmatch so extra text fails.",
                'return bool(re.fullmatch(r"[0-9a-f]{4}\\.[0-9a-f]{4}\\.[0-9a-f]{4}", text))',
            ],
            alternatives=[
                'import re\n\n\ndef valid_mac(text):\n    return bool(re.fullmatch(r"[0-9a-f]{4}(\\.[0-9a-f]{4}){2}", text))\n\n\nprint(valid_mac("001c.73aa.0001"))\n',
            ],
        ),
    ],
)
