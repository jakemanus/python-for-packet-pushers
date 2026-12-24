"""APIs lesson 6: RESTCONF. Reading and changing one interface."""
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, Reorder, SpotBug, TapFill, Variant
from pfpp.text import rules

BASE = '''BASE = "https://core1/restconf/data/ietf-interfaces:interfaces"
AUTH = ("netops", "lab123")
HEADERS = {
    "Accept": "application/yang-data+json",
    "Content-Type": "application/yang-data+json",
}
'''
SETUP = "import requests\n\n" + BASE
GI2 = '{\n  "ietf-interfaces:interface": {\n    "name": "GigabitEthernet2",\n    "type": "iana-if-type:ethernetCsmacd",\n    "description": "",\n    "enabled": true\n  }\n}'
SET = {
    "Already set for you": 'BASE     # interfaces address\nAUTH     # user and password\nHEADERS  # asks for JSON',
}
PATH = "<code>f\"{BASE}/interface=GigabitEthernet2\"</code> is the address of one interface."
PATCH = "<code>requests.patch</code> changes only the fields you send. <code>requests.get</code> only reads."
DONE = "A successful change answers with status 204, which means \"done, nothing to send back\"."

STARTER = SETUP + '''

def describe(name, text):
    url = f"{BASE}/interface={name}"
    # your code here
    return None


print(describe("GigabitEthernet2", "to spine2"))
print(describe("GigabitEthernet9", "no such port"))
'''
BODY = '''    body = {"ietf-interfaces:interface": {"description": text}}
    r = requests.patch(url, json=body, headers=HEADERS, auth=AUTH, timeout=5)
    return r.status_code == 204
'''

LESSON = Lesson(
    id="apis-l06",
    title="RESTCONF: read and change an interface",
    minutes=10,
    steps=[
        Explain(
            id="apis-l06-explain",
            body=(
                "<p><b>RESTCONF</b> is a standard API that many vendors' routers support, including Cisco IOS XE. Every piece of config has its own address, "
                "so you can ask for exactly one interface.</p>"
                "<ul><li>The address follows a <b>YANG model</b>, a published description of the config. <code>ietf-interfaces</code> is the standard one for interfaces.</li>"
                "<li>The <code>Accept</code> header says which format you want back. Without it, some devices answer in XML.</li></ul>"
                "<p>The answer is wrapped in one key named after the model: <code>\"ietf-interfaces:interface\"</code>.</p>"
            ),
            example=(
                SETUP +
                '\nr = requests.get(f"{BASE}/interface=GigabitEthernet1",\n'
                "                 headers=HEADERS, auth=AUTH, timeout=5)\n"
                "r.raise_for_status()\n"
                'intf = r.json()["ietf-interfaces:interface"]\n'
                'print(intf["name"], "|", intf["description"], "|", intf["enabled"])\n'
            ),
        ),
        Predict(
            id="apis-l06-predict",
            prompt="What does this print?",
            note=rules(PATH, "JSON's <code>true</code> becomes Python's <code>True</code>.", "<code>not x</code> is True when x is empty text."),
            setup=SETUP, given={**SET, "What core1 answers": GI2},
            code='r = requests.get(f"{BASE}/interface=GigabitEthernet2",\n                 headers=HEADERS, auth=AUTH, timeout=5)\nintf = r.json()["ietf-interfaces:interface"]\nprint(intf["enabled"], not intf["description"])',
            options=["True True", "True False", "true true", "False True"],
            answer=0,
        ),
        Explain(
            id="apis-l06-explain-patch",
            body=(
                "<p>To <b>change</b> something, send the same shape back with <code>requests.patch</code>. "
                "Include only the fields you want to change, and the rest stay as they are.</p>"
                "<ul><li><code>Content-Type</code> says which format you're sending. RESTCONF wants <code>application/yang-data+json</code>.</li>"
                "<li>Success is status <b>204</b>: done, nothing to send back.</li></ul>"
                "<p>Be careful with <code>requests.put</code>. It <b>replaces</b> the whole interface with what you send, so anything you left out is gone.</p>"
            ),
            example=(
                SETUP +
                '\nurl = f"{BASE}/interface=GigabitEthernet3"\n'
                'body = {"ietf-interfaces:interface": {"description": "to leaf3"}}\n'
                "r = requests.patch(url, json=body, headers=HEADERS, auth=AUTH, timeout=5)\n"
                "print(r.status_code)\n"
                "r = requests.get(url, headers=HEADERS, auth=AUTH, timeout=5)\n"
                'print(r.json()["ietf-interfaces:interface"]["description"])\n'
            ),
        ),
        TapFill(
            id="apis-l06-tap",
            prompt="Fill the blanks so it changes the description of GigabitEthernet2 and prints: 204",
            note=rules(
                PATCH, DONE,
                "<code>json=</code> sends a dict as the request's content. <code>params=</code> adds filters to the end of the address.",
            ),
            setup=SETUP, given=SET,
            code='body = {"ietf-interfaces:interface": {"description": "to spine2"}}\nr = requests.{0}(f"{BASE}/interface=GigabitEthernet2",\n                   {1}=body, headers=HEADERS, auth=AUTH, timeout=5)\nprint(r.status_code)',
            tokens=["get", "patch", "params", "json"],
            answer=["patch", "json"],
        ),
        SpotBug(
            id="apis-l06-bug",
            prompt=(
                "This should shut down GigabitEthernet2 and print 204. It prints 400, which means core1 couldn't make sense of the body. Tap the broken line."
            ),
            note=rules(
                "The body needs the same shape as the answer to a get: the fields sit inside <code>\"ietf-interfaces:interface\"</code>.",
                "<code>enabled</code> is False when an interface is shut down.", DONE,
            ),
            setup=SETUP, given={**SET, "What a get answers": GI2},
            code='url = f"{BASE}/interface=GigabitEthernet2"\nbody = {"enabled": False}\nr = requests.patch(url, json=body, headers=HEADERS, auth=AUTH, timeout=5)\nprint(r.status_code)',
            bug_line=1,
            fixed_line='body = {"ietf-interfaces:interface": {"enabled": False}}',
            explanation="The field was sent without its wrapper, so the device can't tell what it belongs to.",
        ),
        Reorder(
            id="apis-l06-reorder",
            prompt="GigabitEthernet3 is shut down. Put the lines in order so it's enabled first and then checked, printing: True",
            note=rules(PATCH, "Read the interface after the change, or you'll see its old state.", "A line can only use a variable after the line that creates it."),
            setup=SETUP, given=SET,
            lines=[
                'url = f"{BASE}/interface=GigabitEthernet3"',
                'body = {"ietf-interfaces:interface": {"enabled": True}}',
                "requests.patch(url, json=body, headers=HEADERS, auth=AUTH, timeout=5)",
                "r = requests.get(url, headers=HEADERS, auth=AUTH, timeout=5)",
                'print(r.json()["ietf-interfaces:interface"]["enabled"])',
            ],
        ),
        AnotherWay(
            id="apis-l06-another",
            prompt="Different ways to read the description of GigabitEthernet1. Which ones give the same text?",
            note=rules(
                "<code>requests.Session()</code> remembers headers and a login, and uses them for each request you make with it.",
                "The <code>Accept</code> header asks for JSON. Without it, core1 answers in XML, and <code>r.json()</code> raises an error.",
            ),
            setup=SETUP + 'url = f"{BASE}/interface=GigabitEthernet1"\nKEY = "ietf-interfaces:interface"\n',
            given={"Already set for you": SET["Already set for you"] + '\nurl      # address of Gi1\nKEY = "ietf-interfaces:interface"'},
            target="text",
            reference='r = requests.get(url, headers=HEADERS, auth=AUTH, timeout=5)\ntext = r.json()[KEY]["description"]',
            variants=[
                Variant(code='s = requests.Session()\ns.headers.update(HEADERS)\ns.auth = AUTH\ntext = s.get(url, timeout=5).json()[KEY]["description"]', same=True,
                        why="The session adds the headers and login by itself."),
                Variant(code='r = requests.get(url, auth=AUTH, timeout=5)\ntext = r.json()[KEY]["description"]', same=False,
                        why="No Accept header, so the answer is XML and .json() fails."),
                Variant(code='intf = requests.get(url, headers=HEADERS, auth=AUTH, timeout=5).json()[KEY]\ntext = intf["description"]', same=True,
                        why="The same request, with a name for the interface."),
            ],
            when_to_use="Use a Session when you make several requests to the same device. It's less typing, and faster because it keeps the connection open.",
        ),
        Code(
            id="apis-l06-code",
            prompt=(
                "Finish <code>describe(name, text)</code>. It sets the description of one interface on core1, and <b>returns</b> <code>True</code> if the device answers with "
                "status 204, or <code>False</code> for any other status. GigabitEthernet2 exists, so the first call should give True. GigabitEthernet9 doesn't, so the second should give False."
            ),
            note=rules(
                PATCH, DONE,
                "The body has this shape: <code>{\"ietf-interfaces:interface\": {\"description\": \"...\"}}</code>",
                "Send <code>json=</code>, <code>headers=HEADERS</code> and <code>auth=AUTH</code>.",
            ),
            starter=STARTER,
            solution=STARTER.replace("    # your code here\n    return None\n", BODY),
            checks=(
                'check("a real interface", describe("GigabitEthernet2", "to spine2"), True)\n'
                'check("one that doesn\'t exist", describe("GigabitEthernet9", "x"), False)\n'
                'describe("GigabitEthernet3", "to leaf9")\n'
                '_r = requests.get(f"{BASE}/interface=GigabitEthernet3", headers=HEADERS, auth=AUTH, timeout=5)\n'
                'check("the description really changed", _r.json()["ietf-interfaces:interface"]["description"], "to leaf9")\n'
            ),
            hints=[
                'Build the body first: body = {"ietf-interfaces:interface": {"description": text}}',
                "r = requests.patch(url, json=body, headers=HEADERS, auth=AUTH, timeout=5)",
                "return r.status_code == 204 gives True or False by itself.",
            ],
        ),
    ],
)
