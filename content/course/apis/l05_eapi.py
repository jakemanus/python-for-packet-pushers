"""APIs lesson 5: Arista eAPI. Show commands in, JSON out."""
from course.apis.common import RUN
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, SpotBug, TapFill, Variant
from pfpp.text import rules

SETUP = "import requests\n\n" + RUN
VERSION = '{\n  "result": [\n    {"version": "4.32.1F", ...}\n  ]\n}'
PORTS = '{\n  "result": [\n    {"interfaceStatuses": {\n      "Ethernet1": {\n        "description": "spine1-uplink",\n        "linkStatus": "connected"\n      },\n      ...\n    }}\n  ]\n}'
BAD = '{\n  "error": {\n    "code": 1002,\n    "message": "CLI command 1 of 1 ..."\n  }\n}'
HELP = {"Already set for you": "run(host, cmds)\n# sends a list of show commands\n# to a switch, returns the answer"}
ORDER = "<code>answer[\"result\"]</code> is a list with one item per command, in the order you sent them. <code>[0]</code> is the first."
ERR = "If a command is wrong, the answer has an <code>\"error\"</code> key instead of <code>\"result\"</code>. The status code is still 200."

STARTER = SETUP + '''

def ports_down(host):
    answer = run(host, ["show interfaces status"])
    # your code here
    return []


print("leaf1:", ports_down("leaf1"))
print("leaf2:", ports_down("leaf2"))
'''
BODY = '''    ports = answer["result"][0]["interfaceStatuses"]
    down = []
    for port, info in ports.items():
        if info["linkStatus"] != "connected":
            down.append(port)
    return down
'''

LESSON = Lesson(
    id="apis-l05",
    title="Arista eAPI: show commands as JSON",
    minutes=10,
    steps=[
        Explain(
            id="apis-l05-explain",
            body=(
                "<p>Arista switches have an API too, called <b>eAPI</b>. You send the show commands you already know, and get JSON back instead of columns of text. "
                "It has to be switched on first, under <code>management api http-commands</code>.</p>"
                "<p>Asking with <code>get</code> isn't enough here, because you're sending something. <code>requests.post(url, json=payload)</code> sends a dict as JSON. "
                "Most of the payload never changes, only <code>cmds</code> does.</p>"
                "<ul><li><code>auth=(user, password)</code> logs in with a username and password.</li>"
                "<li>The answers are in <code>result</code>: a list with one item per command, in order.</li></ul>"
                "<p>Real switches often use a certificate your computer doesn't know. Point <code>verify=</code> at your company's CA file rather than turning the check off.</p>"
            ),
            example=(
                "import requests\n\n"
                "payload = {\n"
                '    "jsonrpc": "2.0",\n'
                '    "method": "runCmds",\n'
                '    "params": {"version": 1, "cmds": ["show hostname", "show version"], "format": "json"},\n'
                '    "id": "1",\n'
                "}\n"
                'r = requests.post("https://leaf1/command-api", json=payload,\n'
                '                  auth=("netops", "lab123"), timeout=5)\n'
                "r.raise_for_status()\n"
                'result = r.json()["result"]\n'
                'print(result[0]["hostname"])\n'
                'print(result[1]["version"])\n'
            ),
        ),
        Predict(
            id="apis-l05-predict",
            prompt="Two commands go out in one request. What does this print?",
            note=rules(ORDER, "<code>len()</code> counts the items in a list."),
            setup=SETUP,
            given={**HELP, "What each command gives": '"show version":\n  {"version": "4.32.1F", ...}\n"show hostname":\n  {"hostname": "leaf1", ...}'},
            code='answer = run("leaf1", ["show version", "show hostname"])\nprint(len(answer["result"]))\nprint(answer["result"][1]["hostname"])',
            options=["2\nleaf1", "1\nleaf1", "2\n4.32.1F", "2\nKeyError"],
            answer=0,
        ),
        TapFill(
            id="apis-l05-tap",
            prompt="Fill the blanks so it sends the payload to the switch, logged in, and prints the version: 4.32.1F",
            note=rules(
                "<code>requests.post</code> sends data. <code>requests.get</code> only asks, and eAPI doesn't accept it.",
                "<code>json=payload</code> sends a dict as JSON. <code>auth=(user, password)</code> logs in. <code>params=</code> adds filters to the address.",
            ),
            setup=(
                'import requests\n\npayload = {\n    "jsonrpc": "2.0",\n    "method": "runCmds",\n'
                '    "params": {"version": 1, "cmds": ["show version"], "format": "json"},\n    "id": "1",\n}\nLOGIN = ("netops", "lab123")\n'
            ),
            given={
                "Already set for you": 'import requests\n\npayload = {...}  # runs show version\nLOGIN = ("netops", "lab123")',
                "What the switch answers": VERSION,
            },
            code='url = "https://leaf1/command-api"\nr = requests.{0}(url, {1}=payload, {2}=LOGIN, timeout=5)\nprint(r.json()["result"][0]["version"])',
            tokens=["get", "post", "params", "json", "auth"],
            answer=["post", "json", "auth"],
        ),
        SpotBug(
            id="apis-l05-bug",
            prompt="This should print leaf1's version, 4.32.1F. It crashes with a TypeError instead. Tap the broken line.",
            note=rules(ORDER, "A list is indexed with a number, and a dict with a key."),
            setup=SETUP, given={**HELP, "What the switch answers": VERSION},
            code='answer = run("leaf1", ["show version"])\nfirst = answer["result"]\nprint(first["version"])',
            bug_line=1,
            fixed_line='first = answer["result"][0]',
            explanation="result is a list, even for one command. Take item 0 first.",
        ),
        Explain(
            id="apis-l05-explain-errors",
            body=(
                "<p>One trap: if a command is wrong, eAPI still answers with status <b>200</b>, so <code>raise_for_status()</code> is happy. "
                "The request worked. The command didn't.</p>"
                "<p>The sign is in the JSON: an <code>error</code> key instead of <code>result</code>. Check for it before you read the result.</p>"
            ),
            example=(
                SETUP +
                '\nfor cmd in ["show version", "show verison"]:\n'
                '    answer = run("leaf1", [cmd])\n'
                '    if "error" in answer:\n'
                '        print("Problem:", answer["error"]["message"])\n'
                "    else:\n"
                '        print("OK:", answer["result"][0]["version"])\n'
            ),
        ),
        Predict(
            id="apis-l05-predict-error",
            prompt="The command has a typo: verison. What does this print?",
            note=rules(ERR, "<code>\"error\" in answer</code> is True when the dict has a key called error."),
            setup=SETUP, given={**HELP, "What a wrong command gives": BAD},
            code='answer = run("leaf1", ["show verison"])\nif "error" in answer:\n    print("code", answer["error"]["code"])\nelse:\n    print(answer["result"][0]["version"])',
            options=["code 1002", "4.32.1F", "code 200", "HTTPError"],
            answer=0,
        ),
        AnotherWay(
            id="apis-l05-another",
            prompt="Different ways to count the ports that are connected. Which ones give the same up?",
            note=rules(
                "<code>ports.values()</code> goes through the inner dicts. Looping over <code>ports</code> itself gives the keys: the port names.",
                "<code>sum(1 for x in items if test)</code> counts the items that pass the test.",
                "<code>len([...])</code> counts the items in a list.",
            ),
            setup='ports = {\n  "Ethernet1": {"linkStatus": "connected"},\n  "Ethernet2": {"linkStatus": "notconnect"},\n  "Ethernet3": {"linkStatus": "connected"},\n}',
            target="up",
            reference='up = 0\nfor name, info in ports.items():\n    if info["linkStatus"] == "connected":\n        up += 1',
            variants=[
                Variant(code='up = sum(1 for info in ports.values() if info["linkStatus"] == "connected")', same=True,
                        why="Adds 1 for each port that passes the test."),
                Variant(code='up = len([p for p in ports if ports[p]["linkStatus"] == "connected"])', same=True,
                        why="p is the port name, and ports[p] looks up its details."),
                Variant(code='up = len(ports)', same=False,
                        why="That counts every port, connected or not: 3."),
            ],
            when_to_use="The loop is easiest to extend. Use sum or len when a count is all you need.",
        ),
        Code(
            id="apis-l05-code",
            prompt=(
                "Finish <code>ports_down(host)</code>: it <b>returns</b> a list of the ports whose <code>linkStatus</code> isn't <code>connected</code>. "
                "The request is already made. For leaf1 it should return <code>[\"Ethernet4\"]</code>, and for leaf2 <code>[\"Ethernet2\"]</code>."
            ),
            note=rules(
                ORDER,
                "The ports are in a dict under <code>interfaceStatuses</code>, with the port name as the key. <code>for port, info in ports.items():</code> gives you both.",
            ),
            given={"What the switch answers": PORTS},
            starter=STARTER,
            solution=STARTER.replace("    # your code here\n    return []\n", BODY),
            checks='check("leaf1", ports_down("leaf1"), ["Ethernet4"])\ncheck("leaf2", ports_down("leaf2"), ["Ethernet2"])\n',
            hints=[
                'Step down to the ports: ports = answer["result"][0]["interfaceStatuses"]',
                "Start with down = [], then for port, info in ports.items():",
                'if info["linkStatus"] != "connected": down.append(port). After the loop: return down',
            ],
            alternatives=[STARTER.replace(
                "    # your code here\n    return []\n",
                '    ports = answer["result"][0]["interfaceStatuses"]\n    return [port for port, info in ports.items() if info["linkStatus"] != "connected"]\n',
            )],
        ),
    ],
)
