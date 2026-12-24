"""Core lesson 7: JSON lists, missing keys, broken JSON. Migrated from CoreWeave-Prep lessons.py lesson 18."""
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, SpotBug, Variant

TAIL = '''

inventory = """[
  {"hostname": "leaf1", "site": "dc1"},
  {"hostname": "leaf2", "site": "dc2"},
  {"hostname": "oob1"}
]"""
print(sites(inventory))
print(sites("[{oops"))
'''

LESSON = Lesson(
    id="core-l07",
    title="JSON lists, missing keys, broken JSON",
    minutes=9,
    steps=[
        Explain(
            id="core-l07-explain",
            body=(
                "<p>Inventories usually come as a JSON <b>list</b> of devices (it starts with <code>[</code>). "
                "<code>json.loads</code> gives you a list of dicts, so loop straight over it: <code>for dev in data:</code>.</p>"
                "<p><b>Missing keys:</b> if a device has no <code>\"site\"</code>, <code>dev[\"site\"]</code> crashes with <code>KeyError</code>. "
                "<code>dev.get(\"site\", \"unknown\")</code> gives <code>\"unknown\"</code> instead.</p>"
                "<p><b>Broken JSON:</b> <code>json.loads</code> raises <code>json.JSONDecodeError</code>. Catch it with "
                "<code>except json.JSONDecodeError as e:</code> and tell the operator what went wrong.</p>"
            ),
            example=(
                "import json\n\n"
                'text = \'[{"hostname": "leaf1", "site": "dc1"}, {"hostname": "leaf2"}]\'\n'
                "for dev in json.loads(text):\n"
                '    print(dev["hostname"], "is at", dev.get("site", "unknown"))\n\n'
                "try:\n"
                "    json.loads('{\"ok\": ')\n"
                "except json.JSONDecodeError as e:\n"
                '    print("Not valid JSON:", e)\n'
            ),
        ),
        Predict(
            id="core-l07-predict",
            prompt="What does this print?",
            note=(
                "<ul><li><code>json.loads</code> turns this text into a list of two dicts. <code>devs[0]</code> is the first.</li>"
                "<li><code>d.get(key, x)</code> gives the value for the key, or <code>x</code> when the key is missing.</li></ul>"
            ),
            code='import json\ndevs = json.loads(\'[{"hostname": "leaf1"}, {"hostname": "oob1", "site": "dc9"}]\')\nprint(devs[0].get("site", "unknown"))',
            options=["unknown", "dc9", "None", "KeyError"],
            answer=0,
        ),
        SpotBug(
            id="core-l07-bug",
            prompt="oob1 really has no site, and the data is correct. where should end up as {'leaf1': 'dc1', 'oob1': 'unknown'}, but this crashes with a KeyError. Tap the line that needs fixing.",
            note="<p><code>dev[\"site\"]</code> raises a <code>KeyError</code> when a dict has no <code>site</code> key. <code>dev.get(\"site\", x)</code> gives <code>x</code> instead.</p>",
            code='devs = [{"hostname": "leaf1", "site": "dc1"}, {"hostname": "oob1"}]\nwhere = {}\nfor dev in devs:\n    where[dev["hostname"]] = dev["site"]',
            bug_line=3,
            fixed_line='    where[dev["hostname"]] = dev.get("site", "unknown")',
            explanation="oob1 has no site, so dev[\"site\"] raises KeyError. .get() with a default handles it.",
        ),
        AnotherWay(
            id="core-l07-another",
            prompt="Different ways to map each hostname to its site. Which ones end up with the same where?",
            note=(
                "<ul><li><code>{key: value for x in items}</code> is a dict comprehension: it adds one key and value per item.</li>"
                "<li><code>d.get(k, x)</code> gives <code>x</code> when the key is missing. <code>d.get(k)</code> with no second value gives <code>None</code>.</li>"
                "<li><code>\"site\" in dev</code> is True when the dict has that key.</li></ul>"
            ),
            setup='devs = [{"hostname": "leaf1", "site": "dc1"}, {"hostname": "oob1"}]',
            target="where",
            reference='where = {}\nfor dev in devs:\n    where[dev["hostname"]] = dev.get("site", "unknown")',
            variants=[
                Variant(code='where = {dev["hostname"]: dev.get("site", "unknown") for dev in devs}', same=True,
                        why="A dict comprehension: key: value for each item."),
                Variant(code='where = {}\nfor dev in devs:\n    if "site" in dev:\n        where[dev["hostname"]] = dev["site"]\n    else:\n        where[dev["hostname"]] = "unknown"', same=True,
                        why="Checks with in first. Longer, same answer."),
                Variant(code='where = {dev["hostname"]: dev.get("site") for dev in devs}', same=False,
                        why="With no default, oob1 maps to None instead of \"unknown\"."),
            ],
            when_to_use="The loop is easiest to debug. The comprehension is nice once it fits on one line.",
        ),
        Code(
            id="core-l07-code",
            prompt=(
                "Finish <code>sites(text)</code>: return a dict of hostname to site, using <code>\"unknown\"</code> when a device has no site. "
                "If the text isn't valid JSON, print a message and return <code>None</code>."
            ),
            starter="import json\n\n\ndef sites(text):\n    # your code here\n    return None\n" + TAIL,
            solution=(
                "import json\n\n\ndef sites(text):\n"
                "    try:\n"
                "        data = json.loads(text)\n"
                "    except json.JSONDecodeError as e:\n"
                '        print("Inventory isn\'t valid JSON:", e)\n'
                "        return None\n"
                "    results = {}\n"
                "    for dev in data:\n"
                '        results[dev["hostname"]] = dev.get("site", "unknown")\n'
                "    return results\n" + TAIL
            ),
            checks='check("sites", sites(inventory), {"leaf1": "dc1", "leaf2": "dc2", "oob1": "unknown"})\ncheck("broken JSON gives None", sites("[{oops"), None)\n',
            hints=[
                "Two parts: load the JSON safely, then build the dict.",
                "try: data = json.loads(text) / except json.JSONDecodeError as e: print something and return None",
                'results = {} then for dev in data: results[dev["hostname"]] = dev.get("site", "unknown")',
            ],
        ),
    ],
)
