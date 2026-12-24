"""Netmiko lesson 3: devices that don't answer and logins that fail."""
from course.netmiko_unit.common import LOGIN, LOGIN_HELP, LOGIN_RULE
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, SpotBug, TapFill, Variant
from pfpp.text import rules

IMPORTS = "from netmiko import ConnectHandler\nfrom netmiko import NetmikoTimeoutException, NetmikoAuthenticationException\n\n"
SETUP = IMPORTS + LOGIN
GIVEN = {"Already set for you": LOGIN_HELP, "The devices": "leaf1  answers\nleaf3  is unreachable\nleaf4  refuses our password"}
TIMEOUT = "<code>NetmikoTimeoutException</code> is raised when a device doesn't answer."
AUTH = "<code>NetmikoAuthenticationException</code> is raised when it answers but refuses the login."
TRY = "When a line in <code>try</code> raises an error, Python skips the rest of the <code>try</code> and runs the matching <code>except</code>."

STARTER = IMPORTS + LOGIN + '''

report = {}
for host in ["leaf1", "leaf2", "leaf3", "leaf4"]:
    # your code here
    with login(host) as conn:
        report[host] = "ok"

print(report)
'''
BODY = '''    try:
        with login(host) as conn:
            report[host] = "ok"
    except NetmikoTimeoutException:
        report[host] = "unreachable"
    except NetmikoAuthenticationException:
        report[host] = "login failed"
'''

LESSON = Lesson(
    id="netmiko-l03",
    title="When a device doesn't answer",
    minutes=9,
    steps=[
        Explain(
            id="netmiko-l03-explain",
            body=(
                "<p>In a list of fifty devices, one is always down. Without a guard, that one crashes the script and you get nothing from the other forty-nine.</p>"
                "<p>Netmiko raises a different error for each problem:</p>"
                "<ul><li><code>NetmikoTimeoutException</code>: the device never answered. Wrong address, link down or a firewall.</li>"
                "<li><code>NetmikoAuthenticationException</code>: it answered, but refused the username or password.</li></ul>"
                "<p>Import both from <code>netmiko</code>, put the login in a <code>try</code>, and note the problem instead of crashing.</p>"
            ),
            example=(
                IMPORTS + LOGIN +
                '\nfor host in ["leaf3", "leaf1"]:\n'
                "    try:\n"
                "        with login(host) as conn:\n"
                "            print(host, conn.find_prompt())\n"
                "    except NetmikoTimeoutException:\n"
                '        print(host, "did not answer")\n'
            ),
        ),
        Predict(
            id="netmiko-l03-predict",
            prompt="leaf4 answers, but refuses our password. What does this print?",
            note=rules(LOGIN_RULE, TIMEOUT, AUTH, TRY),
            setup=SETUP, given=GIVEN,
            code='try:\n    conn = login("leaf4")\n    print("logged in")\nexcept NetmikoTimeoutException:\n    print("no answer")\nexcept NetmikoAuthenticationException:\n    print("bad login")',
            options=["bad login", "no answer", "logged in", "no answer bad login"],
            answer=0,
        ),
        TapFill(
            id="netmiko-l03-tap",
            prompt="leaf3 is unreachable. Fill the blanks so it prints: leaf3 no answer, then leaf1 ok",
            note=rules(TIMEOUT, AUTH, "<code>continue</code> skips to the next item in the loop. <code>break</code> stops the whole loop."),
            setup=SETUP, given=GIVEN,
            code='for host in ["leaf3", "leaf1"]:\n    try:\n        conn = login(host)\n    except {0}:\n        print(host, "no answer")\n        {1}\n    print(host, "ok")',
            tokens=["NetmikoAuthenticationException", "NetmikoTimeoutException", "break", "continue"],
            answer=["NetmikoTimeoutException", "continue"],
        ),
        SpotBug(
            id="netmiko-l03-bug",
            prompt=(
                "This should print leaf4 login failed. It crashes with NetmikoAuthenticationException instead. Tap the broken line."
            ),
            note=rules(LOGIN_RULE, TIMEOUT, AUTH, "An <code>except</code> only catches the error it names. Any other error still crashes the script."),
            setup=SETUP, given=GIVEN,
            code='host = "leaf4"\ntry:\n    conn = login(host)\n    print(host, "ok")\nexcept NetmikoTimeoutException:\n    print(host, "login failed")',
            bug_line=4,
            fixed_line="except NetmikoAuthenticationException:",
            explanation="It catches the wrong error. A refused password is an authentication error, not a timeout.",
        ),
        AnotherWay(
            id="netmiko-l03-another",
            prompt="leaf3 is unreachable. Different ways to end up with status set to \"failed\". Which ones give the same status?",
            note=rules(
                TIMEOUT, AUTH,
                "<code>except (A, B):</code> catches either error.",
                "<code>except Exception:</code> catches nearly every kind of error.",
            ),
            setup=SETUP, given=GIVEN,
            target="status",
            reference='try:\n    login("leaf3")\n    status = "ok"\nexcept NetmikoTimeoutException:\n    status = "failed"',
            variants=[
                Variant(code='try:\n    login("leaf3")\n    status = "ok"\nexcept (NetmikoTimeoutException, NetmikoAuthenticationException):\n    status = "failed"', same=True,
                        why="The pair includes the timeout, so it's caught."),
                Variant(code='try:\n    login("leaf3")\n    status = "ok"\nexcept Exception:\n    status = "failed"', same=True,
                        why="It catches the timeout too, but it would also hide a typo in your own code."),
                Variant(code='try:\n    login("leaf3")\n    status = "ok"\nexcept NetmikoAuthenticationException:\n    status = "failed"', same=False,
                        why="Nothing here catches a timeout, so the script crashes."),
            ],
            when_to_use="Name the errors you expect. Use a separate except for each when the fix is different, and avoid a bare Exception because it hides your own bugs.",
        ),
        Code(
            id="netmiko-l03-code",
            prompt=(
                "This crashes on leaf3, so leaf4 is never tried. Fix the loop so <code>report</code> gets one entry per device: <code>\"ok\"</code> when the login works, "
                "<code>\"unreachable\"</code> when it doesn't answer and <code>\"login failed\"</code> when it refuses the password. "
                "leaf1 and leaf2 work, leaf3 doesn't answer and leaf4 refuses the password."
            ),
            note=rules(TIMEOUT, AUTH, TRY, "One <code>try</code> can have several <code>except</code> parts, one per error."),
            starter=STARTER,
            solution=STARTER[: STARTER.index("    # your code")] + BODY + "\nprint(report)\n",
            checks='check("report", report, {"leaf1": "ok", "leaf2": "ok", "leaf3": "unreachable", "leaf4": "login failed"})\n',
            hints=[
                "Put try: above the with, and indent the with and the line under it by four more spaces.",
                "Then: except NetmikoTimeoutException: report[host] = \"unreachable\"",
                "Add a second one: except NetmikoAuthenticationException: report[host] = \"login failed\"",
            ],
        ),
    ],
)
