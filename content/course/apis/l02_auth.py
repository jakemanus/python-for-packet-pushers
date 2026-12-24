"""APIs lesson 2: tokens in headers, and filters in params."""
from course.apis.common import CODES, DEVICE, JSON, RAISE, SETUP
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, SpotBug, TapFill, Variant
from pfpp.text import rules

LIST = '{\n  "count": 3,\n  "next": null,\n  "results": [\n    {"name": "leaf1", ...},\n    {"name": "leaf2", ...},\n    {"name": "leaf3", ...}\n  ]\n}'
SET = {"Already set for you": SETUP.strip()}
HEAD = "<code>headers=HEADERS</code> sends extra information with the request. This controller wants its token there."
PARAMS = "<code>params={\"site\": \"dc1\"}</code> adds a filter to the end of the address: <code>?site=dc1</code>."

STARTER = SETUP + '''
names = []
# your code here

print(names)
'''
BODY = '''r = requests.get(
    f"{API}/devices", headers=HEADERS,
    params={"site": "dc2"}, timeout=5,
)
r.raise_for_status()
for dev in r.json()["results"]:
    names.append(dev["name"])
'''

LESSON = Lesson(
    id="apis-l02",
    title="Tokens and filters",
    minutes=9,
    steps=[
        Explain(
            id="apis-l02-explain",
            body=(
                "<p>Most APIs want to know who you are. You create a <b>token</b> in the controller's settings, then send it in the request's <b>headers</b>. "
                "The exact header is in the API's docs. This controller wants <code>Authorization: Token ...</code>, and others use <code>Bearer</code>.</p>"
                "<p>Without a good token you get status <b>401</b>. Python won't complain by itself, so call <code>r.raise_for_status()</code>: "
                "it does nothing when all is well, and raises an error for any status of 400 or more.</p>"
                "<p>A token is a password. Keep it out of the script, in an environment variable. It's written out here so you can see it.</p>"
            ),
            example=(
                SETUP +
                '\nr = requests.get(f"{API}/devices/leaf1", timeout=5)\n'
                "print(r.status_code)\n"
                'r = requests.get(f"{API}/devices/leaf1", headers=HEADERS, timeout=5)\n'
                "r.raise_for_status()\n"
                'print(r.status_code, r.json()["mgmt_ip"])\n'
            ),
        ),
        Predict(
            id="apis-l02-predict",
            prompt="The controller has no device called leaf99. What does this print?",
            note=rules(HEAD, CODES),
            setup=SETUP, given=SET,
            code='r = requests.get(f"{API}/devices/leaf99", headers=HEADERS, timeout=5)\nprint(r.status_code)',
            options=["404", "200", "401", "None"],
            answer=0,
        ),
        TapFill(
            id="apis-l02-tap",
            prompt="Fill the blanks so it sends the token, stops with an error if the request was refused, and prints: 10.0.0.11",
            note=rules(HEAD, RAISE, JSON),
            setup=SETUP, given={**SET, "What /devices/leaf1 answers": DEVICE},
            code='r = requests.get(f"{API}/devices/leaf1", {0}=HEADERS, timeout=5)\nr.{1}()\nprint(r.json()["mgmt_ip"])',
            tokens=["params", "headers", "raise_error", "raise_for_status"],
            answer=["headers", "raise_for_status"],
        ),
        Explain(
            id="apis-l02-explain-params",
            body=(
                "<p>Let the controller do the filtering. <code>params</code> takes a dict and adds it to the end of the address, after a <code>?</code>. "
                "The API's docs say which filters it knows. This one has <code>site</code>, <code>role</code> and <code>status</code>.</p>"
                "<p>A list of devices comes back as a dict with a <code>count</code> and the devices under <code>results</code>.</p>"
            ),
            example=(
                SETUP +
                "\nr = requests.get(\n"
                '    f"{API}/devices", headers=HEADERS,\n'
                '    params={"site": "dc1", "role": "leaf"}, timeout=5,\n'
                ")\n"
                "print(r.url)\n"
                "data = r.json()\n"
                'print(data["count"])\n'
                'for dev in data["results"]:\n'
                '    print(dev["name"], dev["mgmt_ip"])\n'
            ),
        ),
        SpotBug(
            id="apis-l02-bug",
            prompt="This should print the names of the leaves: leaf1, leaf2 and leaf3. It crashes with a TypeError instead. Tap the broken line.",
            note=rules(HEAD, PARAMS, JSON, "Looping over a dict gives you its keys, which are text."),
            setup=SETUP, given={**SET, "What this request answers": LIST},
            code='r = requests.get(f"{API}/devices", headers=HEADERS,\n                 params={"role": "leaf", "site": "dc1"}, timeout=5)\nfor dev in r.json():\n    print(dev["name"])',
            bug_line=2,
            fixed_line='for dev in r.json()["results"]:',
            explanation="The answer is a dict with the list inside it, under results. Looping over the dict itself gives the keys: count, next and results.",
        ),
        AnotherWay(
            id="apis-l02-another",
            prompt="Different ways to ask for the leaves in dc1. Which ones give the same count?",
            note=rules(
                PARAMS + " With two filters, both must match.",
                "In an address, filters start with <code>?</code> and are joined with <code>&amp;</code>.",
                "There are 3 leaves in dc1 and 1 leaf in dc2.",
            ),
            setup=SETUP, given=SET,
            target="count",
            reference='r = requests.get(f"{API}/devices", headers=HEADERS,\n                 params={"site": "dc1", "role": "leaf"}, timeout=5)\ncount = r.json()["count"]',
            variants=[
                Variant(code='r = requests.get(f"{API}/devices?site=dc1&role=leaf", headers=HEADERS, timeout=5)\ncount = r.json()["count"]', same=True,
                        why="The same address, written out by hand."),
                Variant(code='r = requests.get(f"{API}/devices", headers=HEADERS,\n                 params={"role": "leaf"}, timeout=5)\ncount = r.json()["count"]', same=False,
                        why="Without the site filter you also get the leaf in dc2, so the count is 4."),
                Variant(code='r = requests.get(f"{API}/devices?site=dc1&role=leaf", timeout=5)\ncount = r.json()["count"]', same=False,
                        why="No token, so the answer is a 401 with no count in it, and you get a KeyError."),
            ],
            when_to_use="Use params. It takes care of spaces and special characters, and it's easy to add a filter.",
        ),
        Code(
            id="apis-l02-code",
            prompt=(
                "Ask <code>/devices</code> for the devices at site <code>dc2</code>. Send the token, use a filter and set a timeout. "
                "Then build <code>names</code>: a list of their names, in the order the controller gives them. "
                "It should be <code>[\"leaf4\", \"oob1\", \"spine2\"]</code>."
            ),
            note=rules(HEAD, PARAMS, RAISE, "The answer is a dict. The devices are in a list under <code>results</code>, and each one is a dict with a <code>name</code>."),
            starter=STARTER,
            solution=STARTER.replace("# your code here\n", BODY),
            checks='check("names", names, ["leaf4", "oob1", "spine2"])\n',
            hints=[
                'r = requests.get(f"{API}/devices", headers=HEADERS, params={"site": "dc2"}, timeout=5)',
                'Loop over the list inside the answer: for dev in r.json()["results"]:',
                'names.append(dev["name"])',
            ],
        ),
    ],
)
