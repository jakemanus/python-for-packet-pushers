"""Netmiko lesson 5: passwords out of the script, and running it against a real lab."""
from course.netmiko_unit.common import WITH
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, SpotBug, TapFill, Variant
from pfpp.text import rules

ENV_SETUP = 'import os\nos.environ["NET_PASSWORD"] = "lab123"\nos.environ.pop("NET_USER", None)'
ENV_GIVEN = {"Already set for you": "import os", "Environment variables on this computer": "NET_PASSWORD=lab123\n(NET_USER is not set)"}
ENV = "<code>os.environ[\"NAME\"]</code> reads an environment variable as text, and raises a <code>KeyError</code> if it isn't set."
GET = "<code>os.environ.get(\"NAME\", \"x\")</code> reads it too, but gives <code>x</code> if it isn't set."

STARTER = '''import os
from netmiko import ConnectHandler
from netmiko import NetmikoTimeoutException, NetmikoAuthenticationException


def collect(hosts):
    versions = {}
    failed = []
    # your code here
    return versions, failed


versions, failed = collect(["leaf1", "leaf3", "leaf2", "leaf4"])
print("versions:", versions)
print("failed:", failed)
'''
BODY = '''    for host in hosts:
        try:
            with ConnectHandler(
                device_type="arista_eos", host=host,
                username="netops", password=os.environ["NET_PASSWORD"],
            ) as conn:
                output = conn.send_command("show version")
        except (NetmikoTimeoutException, NetmikoAuthenticationException):
            failed.append(host)
            continue
        for line in output.splitlines():
            if line.startswith("Software image version:"):
                versions[host] = line.split()[-1]
'''

LESSON = Lesson(
    id="netmiko-l05",
    title="Ready for a real network",
    minutes=10,
    steps=[
        Explain(
            id="netmiko-l05-explain",
            body=(
                "<p>A password typed into a script ends up in Git, in backups and on a colleague's screen. Keep it outside the file.</p>"
                "<p>An <b>environment variable</b> is a named value your terminal holds and your script can read. Set it before you run the script:</p>"
                "<ul><li>Linux or Mac: <code>export NET_PASSWORD=lab123</code></li>"
                "<li>Windows PowerShell: <code>$env:NET_PASSWORD = \"lab123\"</code></li></ul>"
                "<p>In Python, <code>os.environ[\"NET_PASSWORD\"]</code> reads it. When you run a script by hand, <code>getpass.getpass()</code> is another good choice: "
                "it asks you to type the password and doesn't show it.</p>"
                "<p>The first two lines of this example stand in for your terminal, so it can run here.</p>"
            ),
            example=(
                "import os\n"
                'os.environ["NET_PASSWORD"] = "lab123"\n\n'
                "from netmiko import ConnectHandler\n\n"
                "with ConnectHandler(\n"
                '    device_type="arista_eos", host="leaf1",\n'
                '    username="netops", password=os.environ["NET_PASSWORD"],\n'
                ") as conn:\n"
                "    print(conn.find_prompt())\n"
            ),
        ),
        Predict(
            id="netmiko-l05-predict",
            prompt="What does this print?",
            note=rules(ENV, GET),
            setup=ENV_SETUP, given=ENV_GIVEN,
            code='user = os.environ.get("NET_USER", "netops")\nprint(user)',
            options=["netops", "NET_USER", "None", "KeyError"],
            answer=0,
        ),
        TapFill(
            id="netmiko-l05-tap",
            prompt="Fill the blanks so it reads the password from the environment, and prints how many characters it has instead of the password: 6",
            note=rules(ENV, "<code>len(text)</code> counts the characters. <code>str(x)</code> turns x into text.",
                       "The name in the square brackets has to be the name of the variable."),
            setup=ENV_SETUP, given=ENV_GIVEN,
            code='password = os.environ[{0}]\nprint({1}(password))',
            tokens=['"NET_PASSWORD"', '"lab123"', "len", "str"],
            answer=['"NET_PASSWORD"', "len"],
        ),
        SpotBug(
            id="netmiko-l05-bug",
            prompt=(
                "NET_USER isn't set on this computer, so this should fall back to netops and print netops with 6 characters. "
                "It crashes with KeyError: 'NET_USER' instead. Tap the broken line."
            ),
            note=rules(ENV, GET),
            setup=ENV_SETUP, given=ENV_GIVEN,
            code='user = os.environ["NET_USER"]\npassword = os.environ["NET_PASSWORD"]\nprint(user, "with", len(password), "characters")',
            bug_line=0,
            fixed_line='user = os.environ.get("NET_USER", "netops")',
            explanation="Square brackets insist the variable exists. .get() lets you give a default. For a password, crashing is better than a default.",
        ),
        Explain(
            id="netmiko-l05-explain-lab",
            body=(
                "<p><b>Try it on real network software.</b> You need a computer for this part. "
                "<b>containerlab</b> runs network operating systems as containers on Linux, or inside WSL on Windows. "
                "Nokia's SR Linux is a free download, so it's an easy first device.</p>"
                "<p>1. Install containerlab. The steps are at <b>containerlab.dev</b>.</p>"
                "<p>2. Save this as <code>first.clab.yml</code>:</p>"
                "<pre><code>name: first\ntopology:\n  nodes:\n    leaf1:\n      kind: nokia_srlinux\n      image: ghcr.io/nokia/srlinux:24.10</code></pre>"
                "<p>3. Start it with <code>sudo containerlab deploy</code>, and install Netmiko with <code>pip install netmiko</code>.</p>"
                "<p>4. Point your script at it:</p>"
                "<ul><li><code>device_type</code>: <code>nokia_srl</code></li>"
                "<li><code>host</code>: <code>clab-first-leaf1</code></li>"
                "<li><code>username</code>: <code>admin</code></li>"
                "<li><code>password</code>: <code>NokiaSrl1!</code> (the lab default)</li></ul>"
                "<p>5. Run <code>show version</code>. Its output is laid out differently from Arista's, so your parsing needs a small change. "
                "When you're done, <code>sudo containerlab destroy</code> removes the lab.</p>"
                "<p>On a work network, start with show commands only, and get permission first.</p>"
            ),
        ),
        AnotherWay(
            id="netmiko-l05-another",
            prompt="Different ways to read the password from the environment. Which ones give the same password?",
            note=rules(
                ENV, GET,
                "<code>x or y</code> gives x, unless x is empty or None. Then it gives y.",
            ),
            setup=ENV_SETUP, given=ENV_GIVEN,
            target="password",
            reference='password = os.environ["NET_PASSWORD"]',
            variants=[
                Variant(code='password = os.environ.get("NET_PASSWORD")', same=True,
                        why="The variable is set, so .get() finds it. If it weren't, you'd get None instead of an error."),
                Variant(code='password = os.environ.get("NET_USER") or "NET_PASSWORD"', same=False,
                        why="NET_USER isn't set, so you get the text NET_PASSWORD, not the variable's value."),
                Variant(code='password = "NET_PASSWORD"', same=False,
                        why="That's just the name, as text. Nothing reads the environment."),
            ],
            when_to_use="Use square brackets for things you can't run without, so a missing password stops the script early with a clear error.",
        ),
        Code(
            id="netmiko-l05-code",
            prompt=(
                "Put the whole unit together. Finish <code>collect(hosts)</code>: log in to each host as <code>netops</code>, with the password from the "
                "<code>NET_PASSWORD</code> environment variable, and run <code>show version</code>. Fill <code>versions</code> with each host's software version "
                "(<code>{\"leaf1\": \"4.32.1F\", ...}</code>) and <code>failed</code> with the hosts that don't answer or refuse the login, in order. "
                "The version is the last word of the line <code>Software image version: 4.32.1F</code>."
            ),
            note=rules(
                ENV,
                "<code>ConnectHandler(device_type=\"arista_eos\", host=..., username=..., password=...)</code> logs in. " + WITH,
                "<code>except (NetmikoTimeoutException, NetmikoAuthenticationException):</code> catches both problems.",
            ),
            setup=ENV_SETUP,
            given={"Environment variables on this computer": "NET_PASSWORD=lab123", "The devices": "leaf1 and leaf2 work\nleaf3 doesn't answer\nleaf4 refuses the password"},
            starter=STARTER,
            solution=STARTER.replace("    # your code here\n", BODY),
            checks=(
                'check("versions", versions, {"leaf1": "4.32.1F", "leaf2": "4.30.5M"})\n'
                'check("failed", failed, ["leaf3", "leaf4"])\n'
                'os.environ["NET_PASSWORD"] = "wrong"\n'
                'check("the password comes from the environment", collect(["leaf1"]), ({}, ["leaf1"]))\n'
            ),
            hints=[
                "Loop over hosts, with a try inside. The with ConnectHandler(...) as conn: goes in the try, with password=os.environ[\"NET_PASSWORD\"].",
                "In the except: failed.append(host) and then continue, so the rest of the loop is skipped for that host.",
                "After the try, loop over output.splitlines(), find the line that starts with Software image version: and set versions[host] = line.split()[-1]",
            ],
        ),
    ],
)
