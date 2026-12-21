"""Core lesson 5: JSON. Migrated from CoreWeave-Prep lessons.py lesson 16."""
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, TapFill, Variant

LESSON = Lesson(
    id="core-l05",
    title="JSON: output that's already organized",
    minutes=7,
    steps=[
        Explain(
            id="core-l05-explain",
            body=(
                "<p>Modern switches can give output as <b>JSON</b> instead of a text table. On Arista, add <code>| json</code> to a show command. "
                "JSON is text that looks just like Python dicts and lists.</p>"
                "<p>One line turns it into real Python: <code>data = json.loads(text)</code>. After that it's plain dict lookups, "
                "<code>data[\"hostname\"]</code>. No splitting, no header skipping, no column positions.</p>"
                "<ul><li><code>import json</code> goes at the top, once.</li>"
                "<li>Numbers in JSON come out as real numbers, so no <code>int()</code> needed.</li>"
                "<li><code>loads</code> means \"load from a string\". Say it \"load-s\".</li></ul>"
            ),
            example=(
                "import json\n\n"
                "text = '{\"hostname\": \"leaf1\", \"version\": \"4.32.2F\", \"uptime_days\": 41}'\n"
                "data = json.loads(text)\n"
                "print(type(data))\n"
                'print(data["hostname"])\n'
                'print(data["uptime_days"] + 1)\n'
            ),
        ),
        Predict(
            id="core-l05-predict",
            prompt="What does this print?",
            code="import json\ndata = json.loads('{\"ports\": 48}')\nprint(data[\"ports\"] + 2)",
            options=["50", "482", "TypeError", "48 2"],
            answer=0,
        ),
        TapFill(
            id="core-l05-tap",
            prompt="Fill the blanks to read the hostname out of JSON text",
            code="import json\ntext = '{\"hostname\": \"spine1\"}'\ndata = json.{0}(text)\nprint(data[{1}])",
            tokens=["loads", "load", "dumps", '"hostname"', "hostname"],
            answer=["loads", '"hostname"'],
        ),
        AnotherWay(
            id="core-l05-another",
            prompt="The same switch, read two ways. Which ones give the same ports?",
            setup="import json\ntext = '{\"hostname\": \"spine1\", \"ports\": 64}'\nshow = 'Hostname: spine1\\nPorts: 64'",
            target="ports",
            reference='ports = json.loads(text)["ports"]',
            variants=[
                Variant(code="data = json.loads(text)\nports = data.get(\"ports\")", same=True,
                        why=".get() works on JSON dicts too, and gives None if the key is missing."),
                Variant(code="ports = int(show.splitlines()[1].split()[1])", same=True,
                        why="Screen-scraping the text works, but breaks the day the output format changes."),
                Variant(code="ports = show.splitlines()[1].split()[1]", same=False,
                        why="Without int() this is the text \"64\", not the number 64."),
            ],
            when_to_use="Ask the device for JSON whenever it can give it. Parse text only when it can't.",
        ),
        Code(
            id="core-l05-code",
            prompt="Use <code>json.loads</code> to read <code>text</code>, then set <code>hostname</code> and <code>ports</code> from it (<code>ports</code> should be the number 64).",
            starter="import json\n\ntext = '{\"hostname\": \"spine1\", \"mgmt_ip\": \"10.0.0.2\", \"ports\": 64}'\n\ndata = None       # load the JSON here\nhostname = None\nports = None\n\nprint(hostname, ports)\n",
            solution="import json\n\ntext = '{\"hostname\": \"spine1\", \"mgmt_ip\": \"10.0.0.2\", \"ports\": 64}'\n\ndata = json.loads(text)\nhostname = data[\"hostname\"]\nports = data[\"ports\"]\n\nprint(hostname, ports)\n",
            checks='check("hostname", hostname, "spine1")\ncheck("ports is the number 64", ports, 64)\n',
            hints=[
                "Turn the text into a dict first.",
                "data = json.loads(text)",
                'hostname = data["hostname"] and ports = data["ports"]',
            ],
        ),
    ],
)
