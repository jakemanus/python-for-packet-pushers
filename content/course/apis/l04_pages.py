"""APIs lesson 4: following the next link until every page is read."""
from course.apis.common import JSON, SETUP
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, Reorder, SpotBug, TapFill, Variant
from pfpp.text import rules

PAGE1 = '{\n  "count": 7,\n  "next": "https://...&offset=3",\n  "results": [3 devices]\n}'
LAST = '{\n  "count": 7,\n  "next": null,\n  "results": [1 device]\n}'
SET = {"Already set for you": SETUP.strip(), "Page 1 of /devices": PAGE1, "The last page": LAST}
WHILE = "<code>while url:</code> repeats for as long as <code>url</code> holds text, and stops when it's <code>None</code>."
NEXT = "<code>data[\"next\"]</code> is the address of the next page, or <code>None</code> on the last page."
EXTEND = "<code>a.extend(b)</code> adds each item of b to a. <code>a.append(b)</code> adds b itself as one item."

STARTER = SETUP + '''

def get_all(url):
    items = []
    # your code here
    return items


devices = get_all(f"{API}/devices")
print(len(devices), "devices")
'''
BODY = '''    while url:
        r = requests.get(url, headers=HEADERS, timeout=5)
        r.raise_for_status()
        data = r.json()
        items.extend(data["results"])
        url = data["next"]
'''

LESSON = Lesson(
    id="apis-l04",
    title="Get every page",
    minutes=9,
    steps=[
        Explain(
            id="apis-l04-explain",
            body=(
                "<p>Ask for every device and you may only get the first few. APIs split long lists into <b>pages</b>, and nothing warns you that there's more. "
                "Your audit just quietly misses devices.</p>"
                "<p>This controller sends 3 at a time. Two keys tell you there's more:</p>"
                "<ul><li><code>count</code> is how many there are in total.</li>"
                "<li><code>next</code> is the address of the next page. On the last page it's <code>null</code>, which Python reads as <code>None</code>.</li></ul>"
                "<p>Not every API does it this way, so look for \"pagination\" in its docs. The idea is always the same: keep asking until there's nothing left.</p>"
            ),
            example=(
                SETUP +
                '\ndata = requests.get(f"{API}/devices", headers=HEADERS, timeout=5).json()\n'
                'print("total:", data["count"])\n'
                'print("in this answer:", len(data["results"]))\n'
                'print("next page:", data["next"])\n'
            ),
        ),
        Predict(
            id="apis-l04-predict",
            prompt="There are 7 devices, and each page holds 3. This follows the next link until there isn't one. What does it print?",
            note=rules(WHILE, NEXT, "<code>pages += 1</code> adds 1 to pages."),
            setup=SETUP, given=SET,
            code='url = f"{API}/devices"\npages = 0\nwhile url:\n    data = requests.get(url, headers=HEADERS, timeout=5).json()\n    pages += 1\n    url = data["next"]\nprint(pages)',
            options=["3", "7", "2", "1"],
            answer=0,
        ),
        TapFill(
            id="apis-l04-tap",
            prompt="Fill the blanks so it collects the devices from every page and prints: 7",
            note=rules(
                "<code>while url:</code> repeats until <code>url</code> is <code>None</code>. <code>if url:</code> runs once at most.",
                "In the answer, <code>\"count\"</code> is a number, <code>\"next\"</code> is the next page's address or <code>None</code>, and <code>\"results\"</code> is this page's devices.",
                "<code>devices += [...]</code> adds each item of the list.",
            ),
            setup=SETUP, given=SET,
            code='url = f"{API}/devices"\ndevices = []\n{0} url:\n    data = requests.get(url, headers=HEADERS, timeout=5).json()\n    devices += data[{1}]\n    url = data[{2}]\nprint(len(devices))',
            tokens=["if", "while", '"results"', '"next"', '"count"'],
            answer=["while", '"results"', '"next"'],
        ),
        SpotBug(
            id="apis-l04-bug",
            prompt="There are 7 devices, so this should print 7. It prints 3. Tap the broken line.",
            note=rules(WHILE, NEXT, EXTEND),
            setup=SETUP, given=SET,
            code='url = f"{API}/devices"\ndevices = []\nwhile url:\n    data = requests.get(url, headers=HEADERS, timeout=5).json()\n    devices.append(data["results"])\n    url = data["next"]\nprint(len(devices))',
            bug_line=4,
            fixed_line='    devices.extend(data["results"])',
            explanation="append put each page in as one item, giving a list of 3 lists. extend adds the devices one by one.",
        ),
        Reorder(
            id="apis-l04-reorder",
            prompt="Put the lines in order so it reads every page and prints each page's size: 3, then 3, then 1",
            note=rules(WHILE, NEXT, JSON),
            setup=SETUP, given=SET,
            lines=[
                'url = f"{API}/devices"',
                "while url:",
                "    r = requests.get(url, headers=HEADERS, timeout=5)",
                "    data = r.json()",
                '    print(len(data["results"]))',
                '    url = data["next"]',
            ],
        ),
        AnotherWay(
            id="apis-l04-another",
            prompt="devices holds all 7 devices, already collected. Different ways to list the active leaves' names. Which ones give the same names?",
            note=rules(
                "<code>[f(d) for d in devices if test]</code> keeps the items that pass the test.",
                "<code>and</code> needs both to be true. <code>or</code> needs only one.",
                "leaf1, leaf2 and leaf3 are active. leaf4 is planned. The other three devices aren't leaves, and are active.",
            ),
            setup=(
                'devices = [{"name": n, "role": r, "status": s} for n, r, s in [("spine1", "spine", "active"), ("leaf1", "leaf", "active"), '
                '("leaf2", "leaf", "active"), ("leaf3", "leaf", "active"), ("leaf4", "leaf", "planned"), ("oob1", "oob", "active"), ("spine2", "spine", "active")]]'
            ),
            given={"One item of devices": '{"name": "leaf1",\n "role": "leaf",\n "status": "active"}'},
            target="names",
            reference='names = []\nfor d in devices:\n    if d["role"] == "leaf" and d["status"] == "active":\n        names.append(d["name"])',
            variants=[
                Variant(code='names = [d["name"] for d in devices if d["role"] == "leaf" and d["status"] == "active"]', same=True,
                        why="The same loop and test on one line."),
                Variant(code='names = [d["name"] for d in devices if d["role"] == "leaf" or d["status"] == "active"]', same=False,
                        why="or lets in the planned leaf, and the active spines and oob1 too."),
                Variant(code='leaves = [d for d in devices if d["role"] == "leaf"]\nnames = [d["name"] for d in leaves if d["status"] == "active"]', same=True,
                        why="Two filters, one after the other."),
            ],
            when_to_use="If the API has a filter for it, use that instead: fewer pages to fetch. Filter in Python when it doesn't.",
        ),
        Code(
            id="apis-l04-code",
            prompt=(
                "Finish <code>get_all(url)</code>: it <b>returns</b> one list with the devices from <b>every</b> page, starting at <code>url</code>. "
                "Each answer has this page's devices under <code>results</code>, and the next page's address under <code>next</code> "
                "(<code>None</code> on the last page). For <code>/devices</code> it should return 7 devices."
            ),
            note=rules(WHILE, EXTEND, "Send <code>headers=HEADERS</code> with every request, since each page needs the token."),
            starter=STARTER,
            solution=STARTER.replace("    # your code here\n", BODY),
            checks=(
                'check("7 devices, in order", [d["name"] for d in get_all(f"{API}/devices")], ["spine1", "leaf1", "leaf2", "leaf3", "leaf4", "oob1", "spine2"])\n'
                'check("a list that fits on one page", len(get_all(f"{API}/devices?site=dc2")), 3)\n'
                'check("a list with nothing in it", get_all(f"{API}/devices?site=dc9"), [])\n'
            ),
            hints=[
                "Loop with while url: and make one request each time round.",
                'Inside: data = requests.get(url, headers=HEADERS, timeout=5).json(), then items.extend(data["results"])',
                'The last line of the loop moves on: url = data["next"]',
            ],
        ),
    ],
)
