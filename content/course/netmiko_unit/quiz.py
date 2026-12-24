"""Netmiko test-out quiz: pass it to skip the lessons."""
from course.netmiko_unit.common import LOGIN, LOGIN_HELP, LOGIN_RULE, SEND, SETUP, WITH
from pfpp.schema import Code, Predict, SpotBug, TapFill
from pfpp.text import rules

ERRORS = "from netmiko import ConnectHandler\nfrom netmiko import NetmikoTimeoutException, NetmikoAuthenticationException\n\n" + LOGIN
LOGIN_GIVEN = {"Already set for you": LOGIN_HELP, "The devices": "leaf1  answers\nleaf2  answers\nleaf3  is unreachable"}
STARTER = ERRORS + '''

FIX = ["interface Ethernet1", "mtu 9214"]

fixed = []
skipped = []
for host in ["leaf1", "leaf2", "leaf3"]:
    # your code here
    pass

print("fixed:", fixed)
print("skipped:", skipped)
'''
BODY = '''    try:
        with login(host) as conn:
            section = conn.send_command("show running-config | section Ethernet1")
            if "mtu 9214" not in section:
                conn.send_config_set(FIX)
                conn.save_config()
                fixed.append(host)
    except NetmikoTimeoutException:
        skipped.append(host)
'''

QUIZ = [
    TapFill(
        id="netmiko-quiz-connect",
        prompt="Fill the blanks so it logs in, prints the prompt (leaf1#), and logs out by itself at the end",
        note=rules(
            WITH,
            "<code>**leaf1</code> passes each key and value in the dict as a named setting. <code>*leaf1</code> passes only the keys.",
            "<code>conn.find_prompt()</code> returns the prompt. <code>conn.disconnect()</code> logs out and returns None.",
        ),
        setup=SETUP,
        code="with ConnectHandler({0}leaf1) as conn:\n    print(conn.{1}())",
        tokens=["**", "*", "find_prompt", "disconnect"],
        answer=["**", "find_prompt"],
    ),
    Predict(
        id="netmiko-quiz-text",
        prompt="What does this print?",
        note=rules(SEND, "<code>type(x).__name__</code> is the name of x's type: <code>str</code> is text, <code>list</code> is a list and <code>dict</code> is a dict."),
        setup=SETUP,
        code='with ConnectHandler(**leaf1) as conn:\n    output = conn.send_command("show interfaces status")\nprint(type(output).__name__)',
        options=["str", "list", "dict", "NoneType"],
        answer=0,
    ),
    Predict(
        id="netmiko-quiz-errors",
        prompt="leaf3 never answers. What does this print?",
        note=rules(
            LOGIN_RULE,
            "<code>NetmikoTimeoutException</code> means no answer. <code>NetmikoAuthenticationException</code> means the login was refused.",
            "When a line in <code>try</code> raises an error, Python skips the rest of the <code>try</code> and runs the matching <code>except</code>.",
        ),
        setup=ERRORS, given=LOGIN_GIVEN,
        code='try:\n    login("leaf3")\n    print("ok")\nexcept NetmikoAuthenticationException:\n    print("refused")\nexcept NetmikoTimeoutException:\n    print("silent")',
        options=["silent", "refused", "ok", "ok silent"],
        answer=0,
    ),
    SpotBug(
        id="netmiko-quiz-config",
        prompt="This should add the NTP server to leaf2 and print ntp server 10.9.9.1. It prints an empty line. Tap the broken line.",
        note=rules(
            "<code>send_command</code> is for show commands. <code>send_config_set</code> enters config mode, sends the lines in a list and leaves config mode.",
            "<code>show running-config | include ntp</code> gives only the lines that contain ntp.",
        ),
        setup=ERRORS, given={"Already set for you": LOGIN_HELP, "leaf2's ntp config": "(none)"},
        code='with login("leaf2") as conn:\n    conn.send_command("ntp server 10.9.9.1")\n    print(conn.send_command("show running-config | include ntp"))',
        bug_line=1,
        fixed_line='    conn.send_config_set(["ntp server 10.9.9.1"])',
        explanation="send_command never enters config mode, so the device rejects the line.",
    ),
    Code(
        id="netmiko-quiz-code",
        prompt=(
            "Make sure <code>Ethernet1</code> has <code>mtu 9214</code> on every device. If it doesn't, send the lines in <code>FIX</code>, save the config and "
            "add the host to <code>fixed</code>. If it's already right, leave it alone. If a device doesn't answer, add it to <code>skipped</code> and carry on. "
            "The result should be fixed: <code>[\"leaf2\"]</code> and skipped: <code>[\"leaf3\"]</code>."
        ),
        note=rules(
            "<code>conn.send_command(\"show running-config | section Ethernet1\")</code> returns that interface's config as text.",
            "<code>conn.send_config_set(FIX)</code> sends the lines, and <code>conn.save_config()</code> saves them.",
            "<code>NetmikoTimeoutException</code> is raised when a device doesn't answer.",
        ),
        starter=STARTER,
        solution=STARTER.replace("    # your code here\n    pass\n", BODY),
        checks=(
            'check("fixed", fixed, ["leaf2"])\ncheck("skipped", skipped, ["leaf3"])\n'
            'with login("leaf2") as _c:\n    _start = _c.send_command("show startup-config")\n'
            'check("leaf2\'s saved config has no mtu 1500 left", "mtu 1500" in _start, False)\n'
        ),
        hints=[
            "Replace pass with a try. Inside it: with login(host) as conn: and read the Ethernet1 section.",
            'if "mtu 9214" not in section: then send_config_set(FIX), save_config() and fixed.append(host)',
            "except NetmikoTimeoutException: skipped.append(host)",
        ],
    ),
]
