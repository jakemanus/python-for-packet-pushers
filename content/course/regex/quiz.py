"""Regex test-out quiz: pass it to skip the Regex lessons."""
from pfpp.schema import Code, Predict, SpotBug, TapFill

QUIZ = [
    Predict(
        id="regex-quiz-search",
        prompt="What does this print?",
        note=(
            "<ul><li><code>re.search(pattern, text)</code> finds the first place the pattern fits, or gives <code>None</code>.</li>"
            "<li><code>\\d+</code> is one or more digits.</li>"
            "<li><code>m.group()</code> is the whole text that matched.</li></ul>"
        ),
        code='import re\nm = re.search(r"Et\\d+", "LLDP: neighbor on Et14, was Et2")\nprint(m.group())',
        options=["Et14", "Et1", "Et2", "['Et14', 'Et2']"],
        answer=0,
    ),
    TapFill(
        id="regex-quiz-groups",
        prompt="Fill the blanks so this prints only the AS number, 65001.",
        note=(
            "<ul><li><code>m.group(1)</code> is only what the first pair of parentheses matched, <code>m.group(2)</code> the second. <code>m.group(0)</code> is the whole match. Without parentheses there is no group to ask for.</li>"
            "<li><code>\\S+</code> is one or more characters that aren't spaces. <code>\\d+</code> is one or more digits.</li></ul>"
        ),
        code='import re\nm = re.search(r"neighbor (\\S+) remote-as {0}", "neighbor 10.0.0.1 remote-as 65001")\nprint(m.group({1}))',
        tokens=["(\\d+)", "\\d+", "0", "1", "2"],
        answer=["(\\d+)", "2"],
    ),
    Predict(
        id="regex-quiz-findall",
        prompt="What does this print?",
        note=(
            "<ul><li><code>re.findall(pattern, text)</code> gives a list of every match, as text. If the pattern has one pair of parentheses, you get only what's inside them.</li>"
            "<li><code>\\d+</code> is one or more digits.</li><li>In the text, <code>\\n</code> is a line break.</li></ul>"
        ),
        code='import re\ntext = "vlan 10 name users\\nvlan 20 name voice"\nprint(re.findall(r"vlan (\\d+)", text))',
        options=["['10', '20']", "['vlan 10', 'vlan 20']", "[10, 20]", "['10']"],
        answer=0,
    ),
    SpotBug(
        id="regex-quiz-exact",
        prompt="This should print only the Et1 line, but it prints both. Tap the broken line.",
        note=(
            "<ul><li><code>^</code> is the start of the text.</li>"
            "<li><code>\\b</code> is the edge of a word: the spot between a letter or digit and a space.</li></ul>"
        ),
        code='import re\nfor line in ["Et1 down", "Et10 down"]:\n    if re.search(r"^Et1", line):\n        print(line)',
        bug_line=2,
        fixed_line='    if re.search(r"^Et1\\b", line):',
        explanation="Et1 is also the start of Et10. \\b marks the edge of the word.",
    ),
    Predict(
        id="regex-quiz-sub",
        prompt="What does this print?",
        note=(
            "<ul><li><code>re.sub(pattern, new, text)</code> gives a copy of the text with every match replaced by <code>new</code>.</li>"
            "<li><code>\\1</code> in the replacement puts back what the first parentheses matched.</li>"
            "<li><code>\\S+</code> is one or more characters that aren't spaces.</li></ul>"
        ),
        code='import re\nprint(re.sub(r"(key) \\S+", r"\\1 HIDDEN", "key abc123"))',
        options=["key HIDDEN", "HIDDEN", "key abc123", "1 HIDDEN"],
        answer=0,
    ),
    Code(
        id="regex-quiz-code",
        prompt=(
            "Build <code>downs</code>: a dict from each interface to how many times it went <b>down</b>, as an int. An interface is the word after "
            "<code>Interface</code>, without the comma. Skip every other line. The result should look like <code>{\"Et5\": 2, ...}</code>."
        ),
        note=(
            "<ul><li><code>re.findall(pattern, text)</code> gives a list of every match, as text. If the pattern has one pair of parentheses, you get only what's inside them.</li>"
            "<li><code>\\S+</code> is one or more characters that aren't spaces.</li>"
            "<li><code>d.get(key, 0)</code> gives the value for a key, or 0 if the key isn't there yet.</li></ul>"
        ),
        starter='import re\n\nlog = """10:01 Interface Et5, changed state to down\n10:02 fan 2 failed\n10:03 Interface Et5, changed state to up\n10:04 Interface Et9, changed state to down\n10:06 Interface Et5, changed state to down"""\n\ndowns = {}\n# your code here\n\nprint(downs)\n',
        solution='import re\n\nlog = """10:01 Interface Et5, changed state to down\n10:02 fan 2 failed\n10:03 Interface Et5, changed state to up\n10:04 Interface Et9, changed state to down\n10:06 Interface Et5, changed state to down"""\n\ndowns = {}\nfor port in re.findall(r"Interface (\\S+), changed state to down", log):\n    downs[port] = downs.get(port, 0) + 1\n\nprint(downs)\n',
        checks='check("downs", downs, {"Et5": 2, "Et9": 1})\n',
        hints=[
            "Capture the word between Interface and the comma, on lines that end in down.",
            're.findall(r"Interface (\\S+), changed state to down", log) gives every port that went down.',
            "for each port: downs[port] = downs.get(port, 0) + 1",
        ],
    ),
]
