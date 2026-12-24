"""APIs lesson 1: requests.get, status codes and .json()."""
from course.apis.common import API, GET, JSON
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, SpotBug, TapFill, Variant
from pfpp.text import rules

SETUP = "import requests\n\n" + API
STATUS = '{\n  "status": "ok",\n  "version": "2.4.1",\n  "devices": {\n    "total": 7,\n    "active": 6\n  }\n}'
GIVEN = {"Already set for you": SETUP.strip(), "What /status answers": STATUS}

STARTER = SETUP + '''
r = requests.get(f"{API}/status", timeout=5)
print(r.text)

summary = None
# your code here

print(summary)
'''
BODY = '''data = r.json()
devices = data["devices"]
summary = f"{devices['active']} of {devices['total']} devices active"
'''

LESSON = Lesson(
    id="apis-l01",
    title="Ask a controller a question",
    minutes=8,
    steps=[
        Explain(
            id="apis-l01-explain",
            body=(
                "<p>Controllers, cloud platforms and newer switches have an <b>API</b>: a web address that answers with data instead of a web page. "
                "The answer is JSON, so there's no show output to parse.</p>"
                "<p>The <code>requests</code> library does the talking:</p>"
                "<ul><li><code>r = requests.get(url, timeout=5)</code> asks, and gives up after 5 seconds without an answer.</li>"
                "<li><code>r.status_code</code> is the result as a number. 200 means OK.</li>"
                "<li><code>r.text</code> is the raw answer, as text.</li>"
                "<li><code>r.json()</code> is the answer as Python dicts and lists.</li></ul>"
                "<p><b>The controller and devices here are simulated.</b> Nothing leaves your phone, but the code is the same code you'd use on a real one.</p>"
            ),
            example=(
                SETUP +
                '\nr = requests.get(f"{API}/status", timeout=5)\n'
                "print(r.status_code)\n"
                "print(r.text)\n"
                'print(r.json()["version"])\n'
            ),
        ),
        Predict(
            id="apis-l01-predict",
            prompt="What does this print?",
            note=rules(GET, JSON, "Each pair of square brackets goes one level deeper."),
            setup=SETUP, given=GIVEN,
            code='r = requests.get(f"{API}/status", timeout=5)\ndata = r.json()\nprint(data["devices"]["active"])',
            options=["6", "7", "ok", "KeyError"],
            answer=0,
        ),
        TapFill(
            id="apis-l01-tap",
            prompt="Fill the blanks so it asks the controller for its status and prints the version: 2.4.1",
            note=rules(
                "<code>requests.get</code> asks for data. There is no <code>requests.send</code>.",
                "<code>r.json()</code> is the answer as a dict. <code>r.text</code> is the same answer as plain text, so <code>[\"version\"]</code> doesn't work on it.",
            ),
            setup=SETUP, given=GIVEN,
            code='r = requests.{0}(f"{API}/status", timeout=5)\ndata = r.{1}\nprint(data["version"])',
            tokens=["get", "send", "text", "json()"],
            answer=["get", "json()"],
        ),
        SpotBug(
            id="apis-l01-bug",
            prompt="data should hold the answer as a dict, so that this prints the version, 2.4.1. It crashes with a TypeError instead. Tap the broken line.",
            note=rules(
                "<code>r.text</code> is the answer as one long piece of text. " + JSON,
                "Text can only be indexed with a number. A dict is indexed with a key such as <code>\"version\"</code>.",
            ),
            setup=SETUP, given=GIVEN,
            code='r = requests.get(f"{API}/status", timeout=5)\ndata = r.text\nprint(data["version"])',
            bug_line=1,
            fixed_line="data = r.json()",
            explanation="data was plain text. .json() turns the answer into a dict you can look things up in.",
        ),
        AnotherWay(
            id="apis-l01-another",
            prompt="Different ways to read the number of active devices from the answer. Which ones give the same active?",
            note=rules(
                JSON,
                "<code>json.loads(text)</code> does the same job for any JSON text, and <code>r.text</code> is the answer's text.",
                "<code>d.get(\"key\", 0)</code> gives 0 when the key isn't in d. It only looks at the top level of d.",
            ),
            setup=SETUP + 'import json\n\nr = requests.get(f"{API}/status", timeout=5)\n',
            given={"Already set for you": (SETUP + 'import json\n\nr = requests.get(f"{API}/status", timeout=5)').strip(), "What r.json() gives": STATUS},
            target="active",
            reference='active = r.json()["devices"]["active"]',
            variants=[
                Variant(code='data = json.loads(r.text)\nactive = data["devices"]["active"]', same=True,
                        why="r.json() is a shortcut for exactly this."),
                Variant(code='active = r.json().get("active", 0)', same=False,
                        why="active isn't at the top level, it's inside devices, so you get the default, 0."),
                Variant(code='devices = r.json()["devices"]\nactive = devices["active"]', same=True,
                        why="The same two steps down, with a name for the middle one."),
            ],
            when_to_use="Use r.json(). Name the middle steps when the data is deep, so an error points at the right level.",
        ),
        Code(
            id="apis-l01-code",
            prompt=(
                "The request is already made. Set <code>summary</code> to the text <code>\"6 of 7 devices active\"</code>, using the two numbers from the answer "
                "instead of typing them in."
            ),
            note=rules(JSON, "An f-string puts values into text: <code>f\"{a} of {b}\"</code>."),
            given={"What /status answers": STATUS},
            starter=STARTER,
            solution=STARTER.replace("# your code here\n", BODY),
            checks='check("summary", summary, "6 of 7 devices active")\n',
            hints=[
                "Turn the answer into a dict: data = r.json()",
                'The two numbers are in data["devices"]: one under "active", one under "total".',
                'active = data["devices"]["active"], the same for total, then summary = f"{active} of {total} devices active"',
            ],
        ),
    ],
)
