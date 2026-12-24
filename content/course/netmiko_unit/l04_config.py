"""Netmiko lesson 4: changing config safely. Check first, send only what's needed, verify, save."""
from course.netmiko_unit.common import LOGIN, LOGIN_HELP, LOGIN_RULE, SEND
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, Reorder, SpotBug, TapFill, Variant
from pfpp.text import rules

SETUP = "from netmiko import ConnectHandler\n\n" + LOGIN
GIVEN = {"Already set for you": LOGIN_HELP, "leaf1's ntp config": "ntp server 10.9.9.1", "leaf2's ntp config": "(none)"}
CONFIG = "<code>conn.send_config_set([...])</code> enters config mode, sends each line in the list, and leaves config mode."
SAVE = "<code>conn.save_config()</code> copies the running config to the startup config, so the change survives a reboot."
INCLUDE = "<code>show running-config | include ntp</code> gives only the config lines that contain ntp, or empty text if there are none."

STARTER = "from netmiko import ConnectHandler\n\n" + LOGIN + '''

LINE = "ntp server 10.9.9.1"

changed = []
for host in ["leaf1", "leaf2"]:
    with login(host) as conn:
        running = conn.send_command("show running-config")
        # your code here

print("changed:", changed)
'''
BODY = '''        if LINE not in running:
            conn.send_config_set([LINE])
            conn.save_config()
            changed.append(host)
'''

LESSON = Lesson(
    id="netmiko-l04",
    title="Change config, only where it's needed",
    minutes=10,
    steps=[
        Explain(
            id="netmiko-l04-explain",
            body=(
                "<p><code>send_command</code> is for show commands. To change config, use <code>conn.send_config_set([...])</code>. "
                "It enters config mode, sends each line in your list and leaves again.</p>"
                "<p>List the lines the way you'd type them: first <code>interface Ethernet3</code>, then the lines that go under it.</p>"
                "<p>The change is in the <b>running</b> config only. <code>conn.save_config()</code> saves it so it survives a reboot.</p>"
            ),
            example=(
                "from netmiko import ConnectHandler\n\n" + LOGIN +
                '\nwith login("leaf1") as conn:\n'
                '    conn.send_config_set(["interface Ethernet3", "description server-z"])\n'
                '    print(conn.send_command("show running-config | section Ethernet3"))\n'
                "    conn.save_config()\n"
            ),
        ),
        Predict(
            id="netmiko-l04-predict",
            prompt="The change is made but never saved. What does this print?",
            note=rules(
                CONFIG,
                "The running config is what the device uses now. The startup config is what it loads after a reboot, and only a save updates it.",
                "<code>\"ntp\" in text</code> is True when the text contains ntp.",
            ),
            setup=SETUP, given=GIVEN,
            code='with login("leaf2") as conn:\n    conn.send_config_set(["ntp server 10.9.9.1"])\n    print("ntp" in conn.send_command("show running-config"))\n    print("ntp" in conn.send_command("show startup-config"))',
            options=["True\nFalse", "True\nTrue", "False\nFalse", "False\nTrue"],
            answer=0,
        ),
        TapFill(
            id="netmiko-l04-tap",
            prompt="Fill the blanks so it adds the NTP server to leaf2, then shows the new config line: ntp server 10.9.9.1",
            note=rules(CONFIG, SEND, SAVE, INCLUDE),
            setup=SETUP, given=GIVEN,
            code='with login("leaf2") as conn:\n    conn.{0}(["ntp server 10.9.9.1"])\n    print(conn.{1}("show running-config | include ntp"))',
            tokens=["send_command", "send_config_set", "save_config"],
            answer=["send_config_set", "send_command"],
        ),
        SpotBug(
            id="netmiko-l04-bug",
            prompt=(
                "This should set the MTU on Ethernet1 to 9214, so that the config it prints has the line mtu 9214. The MTU stays at 1500 instead. "
                "Tap the broken line."
            ),
            note=rules(
                CONFIG,
                "Lines under an interface have to come after the <code>interface</code> line, in the same list.",
                "<code>| section Ethernet1</code> shows only that interface's part of the config.",
            ),
            setup=SETUP,
            given={"Already set for you": LOGIN_HELP, "leaf2's config now": "interface Ethernet1\n   description spine1-uplink\n   mtu 1500"},
            code='with login("leaf2") as conn:\n    lines = ["mtu 9214"]\n    conn.send_config_set(lines)\n    print(conn.send_command("show running-config | section Ethernet1"))',
            bug_line=1,
            fixed_line='    lines = ["interface Ethernet1", "mtu 9214"]',
            explanation="Send the interface line first, just as you would by hand.",
        ),
        Explain(
            id="netmiko-l04-explain-check",
            body=(
                "<p>A good change script can run twice without doing anything the second time. Look first, and only send what's missing:</p>"
                "<ul><li><b>Look:</b> read the running config.</li>"
                "<li><b>Decide:</b> is the line already there? Then leave the device alone.</li>"
                "<li><b>Change, save, note it:</b> only if it's missing.</li></ul>"
                "<p>The list of devices you touched is also your change record.</p>"
            ),
            example=(
                "from netmiko import ConnectHandler\n\n" + LOGIN +
                '\nfor host in ["leaf1", "leaf2"]:\n'
                "    with login(host) as conn:\n"
                '        running = conn.send_command("show running-config")\n'
                '    if "ntp server 10.9.9.1" in running:\n'
                '        print(host, "already done")\n'
                "    else:\n"
                '        print(host, "needs the change")\n'
            ),
        ),
        Reorder(
            id="netmiko-l04-reorder",
            prompt="leaf2 is missing the NTP line. Put the lines in order: read the config, change it if needed, save, and finish by printing True",
            note=rules(CONFIG, SAVE, "The last line prints whether the <b>saved</b> config now has the line, so it only prints True after a save."),
            setup=SETUP, given=GIVEN,
            lines=[
                'conn = login("leaf2")',
                'running = conn.send_command("show running-config")',
                'if "ntp server 10.9.9.1" not in running:',
                '    conn.send_config_set(["ntp server 10.9.9.1"])',
                "    conn.save_config()",
                'print("ntp server 10.9.9.1" in conn.send_command("show startup-config"))',
            ],
        ),
        AnotherWay(
            id="netmiko-l04-another",
            prompt="Different ways to build the config lines that set mtu 9214 on two ports. Which ones give the same lines list?",
            note=rules(
                "<code>list.append(x)</code> adds one item. <code>list += [a, b]</code> adds each item of the second list.",
                "<code>f\"interface {p}\"</code> puts the value of p into the text.",
                "The order of a list matters when comparing.",
            ),
            setup='ports = ["Ethernet1", "Ethernet2"]',
            target="lines",
            reference='lines = []\nfor p in ports:\n    lines.append(f"interface {p}")\n    lines.append("mtu 9214")',
            variants=[
                Variant(code='lines = []\nfor p in ports:\n    lines += [f"interface {p}", "mtu 9214"]', same=True,
                        why="Adds both lines in one go."),
                Variant(code='lines = [f"interface {p}" for p in ports] + ["mtu 9214"]', same=False,
                        why="Both interface lines come first, so the MTU would only be set on the last port."),
                Variant(code='lines = []\nfor p in ports:\n    lines.append([f"interface {p}", "mtu 9214"])', same=False,
                        why="append adds the small list itself, so you get a list of lists."),
            ],
            when_to_use="Use += when each port needs several lines. Print the list and read it before you send it.",
        ),
        Code(
            id="netmiko-l04-code",
            prompt=(
                "Make sure both leaves have the line in <code>LINE</code>. For each device where the running config doesn't have it: send it, <b>save</b> the config "
                "and add the host to <code>changed</code>. Leave a device alone if it already has the line. leaf1 has it and leaf2 doesn't, so "
                "<code>changed</code> should end up as <code>[\"leaf2\"]</code>."
            ),
            note=rules(CONFIG, SAVE, "<code>LINE not in running</code> is True when the text doesn't contain the line."),
            starter=STARTER,
            solution=STARTER.replace("        # your code here\n", BODY),
            checks=(
                'check("changed", changed, ["leaf2"])\n'
                'with login("leaf2") as _c:\n'
                '    _run = _c.send_command("show running-config | include ntp")\n'
                '    _start = _c.send_command("show startup-config")\n'
                'check("leaf2 has the line", _run, "ntp server 10.9.9.1")\n'
                'check("and it is saved", "ntp server 10.9.9.1" in _start, True)\n'
            ),
            hints=[
                "Inside the with: if LINE not in running:",
                "Send the line as a list: conn.send_config_set([LINE])",
                "Then conn.save_config() and changed.append(host), both inside the if.",
            ],
        ),
    ],
)
