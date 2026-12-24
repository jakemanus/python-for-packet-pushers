"""Netmiko lesson 2: the same commands on many devices, collected into one result."""
from course.netmiko_unit.common import LOGIN, LOGIN_HELP, LOGIN_RULE, SEND
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, Reorder, SpotBug, TapFill, Variant
from pfpp.text import rules

SETUP = "from netmiko import ConnectHandler\n\n" + LOGIN
GIVEN = {"Already set for you": LOGIN_HELP, "The devices": "leaf1  answers\nleaf2  answers"}
STARTER = "from netmiko import ConnectHandler\n\n" + LOGIN + '''

down = []
for host in ["leaf1", "leaf2"]:
    with login(host) as conn:
        output = conn.send_command("show interfaces status")
    print(output)
    # your code here

print(down)
'''
BODY = '''    for line in output.splitlines():
        if "notconnect" in line:
            down.append((host, line.split()[0]))
'''

LESSON = Lesson(
    id="netmiko-l02",
    title="One loop, many devices",
    minutes=9,
    steps=[
        Explain(
            id="netmiko-l02-explain",
            body=(
                "<p>One device by script saves you nothing. Fifty devices saves you an afternoon. The recipe is the loop you know, with a login inside it.</p>"
                "<p>The settings are the same for each device except <code>host</code>, so put the login in a small function that takes the host. "
                "Then collect one answer per device in a dict.</p>"
            ),
            example=(
                "from netmiko import ConnectHandler\n\n" + LOGIN +
                "\nprompts = {}\n"
                'for host in ["leaf1", "leaf2"]:\n'
                "    with login(host) as conn:\n"
                "        prompts[host] = conn.find_prompt()\n"
                "print(prompts)\n"
            ),
        ),
        Predict(
            id="netmiko-l02-predict",
            prompt="Each device's prompt is its name and a #, such as leaf1#. What does this print?",
            note=rules(
                LOGIN_RULE,
                "<code>conn.find_prompt()</code> returns the prompt as text. <code>.strip(\"#\")</code> removes # from both ends.",
                "<code>names.append(x)</code> adds x to the end of the list.",
            ),
            setup=SETUP, given=GIVEN,
            code='names = []\nfor host in ["leaf2", "leaf1"]:\n    with login(host) as conn:\n        names.append(conn.find_prompt().strip("#"))\nprint(names)',
            options=["['leaf2', 'leaf1']", "['leaf1', 'leaf2']", "['leaf2#', 'leaf1#']", "['leaf1']"],
            answer=0,
        ),
        TapFill(
            id="netmiko-l02-tap",
            prompt="Fill the blanks so it logs in to each device in turn and prints: {'leaf1': 'leaf1#', 'leaf2': 'leaf2#'}",
            note=rules(
                LOGIN_RULE,
                "<code>prompts[host] = x</code> stores x under the key host.",
                "<code>hosts</code> is the whole list. <code>host</code> is the one the loop is on now.",
            ),
            setup=SETUP, given=GIVEN,
            code='hosts = ["leaf1", "leaf2"]\nprompts = {}\nfor host in {0}:\n    with login({1}) as conn:\n        prompts[host] = conn.find_prompt()\nprint({2})',
            tokens=["host", "hosts", "prompts", "conn"],
            answer=["hosts", "host", "prompts"],
        ),
        SpotBug(
            id="netmiko-l02-bug",
            prompt=(
                "This should print both prompts: {'leaf1': 'leaf1#', 'leaf2': 'leaf2#'}. It prints {'leaf1': 'leaf1#', 'leaf2': 'leaf1#'} instead. "
                "Tap the broken line."
            ),
            note=rules(LOGIN_RULE, "<code>host</code> is the device the loop is on now. <code>hosts[0]</code> is always the first one in the list.",
                       "<code>conn.find_prompt()</code> returns the prompt of the device you're logged in to."),
            setup=SETUP, given=GIVEN,
            code='hosts = ["leaf1", "leaf2"]\nprompts = {}\nfor host in hosts:\n    with login(hosts[0]) as conn:\n        prompts[host] = conn.find_prompt()\nprint(prompts)',
            bug_line=3,
            fixed_line="    with login(host) as conn:",
            explanation="It logs in to the first device every time. Use host, the one the loop is on.",
        ),
        Reorder(
            id="netmiko-l02-reorder",
            prompt="Put the lines in order so it prints how many lines of show version each device gives: leaf1 5, then leaf2 5",
            note=rules(LOGIN_RULE, SEND, "<code>.splitlines()</code> makes a list of the lines, and <code>len()</code> counts them.",
                       "A line can only use a variable after the line that creates it."),
            setup=SETUP, given=GIVEN,
            lines=[
                'for host in ["leaf1", "leaf2"]:',
                "    with login(host) as conn:",
                '        output = conn.send_command("show version")',
                "    lines = output.splitlines()",
                "    print(host, len(lines))",
            ],
        ),
        AnotherWay(
            id="netmiko-l02-another",
            prompt="Different ways to pull the software version out of this output. Which ones give the same version?",
            note=rules(
                "<code>re.search(pattern, text).group(1)</code> is what the parentheses matched. <code>\\S+</code> is a run of characters that aren't spaces.",
                "<code>text.split(\"version: \")</code> cuts the text at that phrase. <code>[1]</code> is the part after it, and <code>.split()[0]</code> is the first word of that.",
                "<code>.splitlines()[1]</code> is the second line.",
            ),
            setup='import re\noutput = "Serial number: JPE123\\nSoftware image version: 4.32.1F\\nArchitecture: x86_64"',
            target="version",
            reference='for line in output.splitlines():\n    if line.startswith("Software image version:"):\n        version = line.split()[-1]',
            variants=[
                Variant(code='version = re.search(r"version: (\\S+)", output).group(1)', same=True,
                        why="The parentheses catch the run of characters after \"version: \"."),
                Variant(code='version = output.split("version: ")[1].split()[0]', same=True,
                        why="Cut the text at \"version: \", then take the first word of what follows."),
                Variant(code="version = output.splitlines()[1]", same=False,
                        why="That's the whole second line, label included."),
            ],
            when_to_use="The regex is short and says what it's looking for. The loop is easier to debug when output differs between models.",
        ),
        Code(
            id="netmiko-l02-code",
            prompt=(
                "The loop already fetches <code>show interfaces status</code> from both leaves. Finish it so <code>down</code> holds a "
                "<code>(host, port)</code> tuple for every port whose status is <code>notconnect</code>: "
                "<code>[(\"leaf1\", \"Et4\"), (\"leaf2\", \"Et2\")]</code>. The port is the first word of its line. Run it once to see the output."
            ),
            note=rules(
                "<code>\"notconnect\" in line</code> is True when the line contains that word.",
                "<code>down.append((host, port))</code> adds one tuple. It needs both pairs of parentheses.",
            ),
            starter=STARTER,
            solution=STARTER.replace("    # your code here\n", BODY),
            checks='check("down", down, [("leaf1", "Et4"), ("leaf2", "Et2")])\n',
            hints=[
                "Your code goes inside the for loop, so indent it by four spaces.",
                "for line in output.splitlines(): then if \"notconnect\" in line:",
                "down.append((host, line.split()[0]))",
            ],
        ),
    ],
)
