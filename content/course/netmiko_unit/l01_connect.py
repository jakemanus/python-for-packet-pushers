"""Netmiko lesson 1: ConnectHandler, send_command, disconnect and with."""
from course.netmiko_unit.common import HANDLER, LEAF1, SEND, SETUP, WITH
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, Reorder, SpotBug, TapFill, Variant
from pfpp.text import rules

STARTER = "from netmiko import ConnectHandler\n\n" + LEAF1 + '''
version = None
# your code here

print(version)
'''
BODY = '''with ConnectHandler(**leaf1) as conn:
    output = conn.send_command("show version")
for line in output.splitlines():
    if line.startswith("Software image version:"):
        version = line.split()[-1]
'''

LESSON = Lesson(
    id="netmiko-l01",
    title="Log in and run a show command",
    minutes=9,
    steps=[
        Explain(
            id="netmiko-l01-explain",
            body=(
                "<p>So far the show output was pasted into your script. <b>Netmiko</b> fetches it: it logs in over SSH, runs commands and hands you the text.</p>"
                "<ul><li>Describe the device in a dict. <code>device_type</code> tells Netmiko which CLI to expect, such as "
                "<code>arista_eos</code>, <code>cisco_ios</code> or <code>juniper_junos</code>.</li>"
                "<li><code>ConnectHandler(**leaf1)</code> logs in. The <code>**</code> hands over everything in the dict as settings.</li>"
                "<li><code>conn.send_command(\"...\")</code> runs one command and returns its output as text.</li>"
                "<li><code>conn.disconnect()</code> logs out.</li></ul>"
                "<p><b>The devices here are simulated.</b> Nothing you run in this app touches a real network, but the code is the same code you'd use on one.</p>"
            ),
            example=(
                "from netmiko import ConnectHandler\n\n" + LEAF1 +
                "\nconn = ConnectHandler(**leaf1)\n"
                'print(conn.send_command("show hostname"))\n'
                "conn.disconnect()\n"
            ),
        ),
        Predict(
            id="netmiko-l01-predict",
            prompt="The device answers this command with two lines: \"Hostname: leaf1\" and \"FQDN: leaf1.lab.example\". What does this print?",
            note=rules(HANDLER, SEND, "<code>.splitlines()</code> makes a list of the lines, and <code>[0]</code> is the first one.",
                       "<code>.split()</code> makes a list of the words, and <code>[1]</code> is the second one."),
            setup=SETUP,
            code='conn = ConnectHandler(**leaf1)\noutput = conn.send_command("show hostname")\nfirst = output.splitlines()[0]\nprint(first.split()[1])',
            options=["leaf1", "Hostname:", "leaf1.lab.example", "Hostname: leaf1"],
            answer=0,
        ),
        TapFill(
            id="netmiko-l01-tap",
            prompt="Fill the blanks so it logs in to the device, runs show hostname and prints the output",
            note=rules(
                "<code>ConnectHandler</code> takes settings by name, like <code>host=\"10.0.0.11\"</code>. <code>**</code> in front of a dict turns its keys into those names. "
                "<code>*</code> would pass only the keys, without names.",
                "On a connection, <code>send_command</code> runs a command, and <code>disconnect</code> logs out.",
            ),
            setup=SETUP,
            code='conn = ConnectHandler({0}leaf1)\noutput = conn.{1}("show hostname")\nprint(output)',
            tokens=["*", "**", "disconnect", "send_command"],
            answer=["**", "send_command"],
        ),
        Reorder(
            id="netmiko-l01-reorder",
            prompt="Put the lines in order: log in, get the output, log out, and only then print it",
            note=rules(HANDLER, SEND, "After <code>conn.disconnect()</code> the connection can't run any more commands, but text you saved is still yours."),
            setup=SETUP,
            lines=[
                "conn = ConnectHandler(**leaf1)",
                'output = conn.send_command("show hostname")',
                "conn.disconnect()",
                "print(output)",
            ],
        ),
        Explain(
            id="netmiko-l01-explain-with",
            body=(
                "<p>If your script crashes halfway, <code>disconnect()</code> never runs, and the session stays open on the device. "
                "Devices only allow so many.</p>"
                "<p><code>with</code> fixes that. It's the same idea as <code>with open(...)</code> for files: when the indented part ends, "
                "even because of an error, Netmiko logs out.</p>"
            ),
            example=(
                "from netmiko import ConnectHandler\n\n" + LEAF1 +
                "\nwith ConnectHandler(**leaf1) as conn:\n"
                "    print(conn.find_prompt())\n"
                '    output = conn.send_command("show hostname")\n'
                "print(output.splitlines()[0])\n"
            ),
        ),
        SpotBug(
            id="netmiko-l01-bug",
            prompt=(
                "This should print the first line of show hostname. It crashes because the command runs after the connection is closed. "
                "Tap the broken line."
            ),
            note=rules(WITH, SEND, "Indentation decides what is inside the <code>with</code>."),
            setup=SETUP,
            code='with ConnectHandler(**leaf1) as conn:\n    print("logged in")\noutput = conn.send_command("show hostname")\nprint(output.splitlines()[0])',
            bug_line=2,
            fixed_line='    output = conn.send_command("show hostname")',
            explanation="The line isn't indented, so it runs after with has logged out. Move it inside.",
        ),
        AnotherWay(
            id="netmiko-l01-another",
            prompt="Different ways to fetch the hostname output from leaf1. Which ones give the same output?",
            note=rules(
                WITH,
                "<code>ConnectHandler</code> also accepts the settings written out, instead of a dict with <code>**</code>.",
                "<code>conn.find_prompt()</code> returns the device's prompt, such as <code>leaf1#</code>.",
            ),
            setup=SETUP,
            target="output",
            reference='conn = ConnectHandler(**leaf1)\noutput = conn.send_command("show hostname")\nconn.disconnect()',
            variants=[
                Variant(code='with ConnectHandler(**leaf1) as conn:\n    output = conn.send_command("show hostname")', same=True,
                        why="with does the disconnect for you."),
                Variant(code='conn = ConnectHandler(device_type="arista_eos", host="10.0.0.11",\n                      username="netops", password="lab123")\noutput = conn.send_command("show hostname")\nconn.disconnect()', same=True,
                        why="These are the same four settings as in the dict, written out by name."),
                Variant(code="with ConnectHandler(**leaf1) as conn:\n    output = conn.find_prompt()", same=False,
                        why="That's only the prompt, leaf1#."),
            ],
            when_to_use="Use with in every script. Keep settings in a dict once you have more than one device.",
        ),
        Code(
            id="netmiko-l01-code",
            prompt=(
                "Log in to <code>leaf1</code>, run <code>show version</code> and set <code>version</code> to the software version as text: "
                "<code>\"4.32.1F\"</code>. Get it from the output, don't type it in. In the output, the line you want is "
                "<code>Software image version: 4.32.1F</code>."
            ),
            note=rules(WITH, SEND, "<code>line.startswith(\"...\")</code> checks how a line begins, and <code>line.split()[-1]</code> is its last word."),
            starter=STARTER,
            solution=STARTER.replace("# your code here\n", BODY),
            checks='check("version", version, "4.32.1F")\n',
            hints=[
                "with ConnectHandler(**leaf1) as conn: and inside it, output = conn.send_command(\"show version\")",
                "Loop over output.splitlines() and find the line that starts with Software image version:",
                "On that line: version = line.split()[-1]",
            ],
            alternatives=[
                STARTER.replace("# your code here\n", 'import re\nwith ConnectHandler(**leaf1) as conn:\n    output = conn.send_command("show version")\nversion = re.search(r"Software image version: (\\S+)", output).group(1)\n'),
            ],
        ),
    ],
)
