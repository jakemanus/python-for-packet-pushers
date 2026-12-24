"""APIs test-out quiz: pass it to skip the lessons."""
from course.apis.common import DEVICE, JSON, RAISE, RUN, SETUP
from pfpp.schema import Code, Predict, SpotBug, TapFill
from pfpp.text import rules

SET = {"Already set for you": SETUP.strip()}
STARTER = SETUP + '''

def names_at(site):
    names = []
    # your code here
    return names


print(names_at("dc1"))
'''
BODY = '''    url = f"{API}/devices?site={site}"
    while url:
        r = requests.get(url, headers=HEADERS, timeout=5)
        r.raise_for_status()
        data = r.json()
        for dev in data["results"]:
            names.append(dev["name"])
        url = data["next"]
'''

QUIZ = [
    TapFill(
        id="apis-quiz-get",
        prompt="Fill the blanks so it sends the token and prints leaf1's software version: 4.32.1F",
        note=rules(
            "This controller wants its token in the request's headers. <code>params=</code> adds filters to the end of the address.",
            "<code>r.json()</code> is the answer as a dict. <code>r.text</code> is the answer as plain text.",
        ),
        setup=SETUP, given={**SET, "What /devices/leaf1 answers": DEVICE},
        code='r = requests.get(f"{API}/devices/leaf1", {0}=HEADERS, timeout=5)\nprint(r.{1}["os_version"])',
        tokens=["params", "headers", "text", "json()"],
        answer=["headers", "json()"],
    ),
    Predict(
        id="apis-quiz-status",
        prompt="This request is sent without a token, and the controller answers with status 401. What does this print?",
        note=rules(RAISE, "<code>HTTPError</code> is a kind of <code>RequestException</code>.",
                   "When a line in <code>try</code> raises an error, Python skips the rest of the <code>try</code> and runs the matching <code>except</code>."),
        setup=SETUP, given=SET,
        code='try:\n    r = requests.get(f"{API}/devices", timeout=5)\n    r.raise_for_status()\n    print("ok")\nexcept requests.exceptions.RequestException:\n    print("refused")',
        options=["refused", "ok", "401", "ok refused"],
        answer=0,
    ),
    SpotBug(
        id="apis-quiz-pages",
        prompt="There are 7 devices, 3 to a page, so this should print 7. It prints 1 instead. Tap the broken line.",
        note=rules(
            "<code>while url:</code> repeats until <code>url</code> is <code>None</code>.",
            "<code>data[\"next\"]</code> is the address of the next page, or <code>None</code> on the last page. <code>data[\"results\"]</code> is this page's devices.",
            "<code>x = y</code> replaces the old value of x. <code>x += y</code> adds to it.",
        ),
        setup=SETUP, given=SET,
        code='url = f"{API}/devices"\ntotal = 0\nwhile url:\n    data = requests.get(url, headers=HEADERS, timeout=5).json()\n    total = len(data["results"])\n    url = data["next"]\nprint(total)',
        bug_line=4,
        fixed_line='    total += len(data["results"])',
        explanation="Each page overwrote the total, so only the last page's 1 device was left. Add to it instead.",
    ),
    Predict(
        id="apis-quiz-eapi",
        prompt="What does this print?",
        note=rules(
            "<code>answer[\"result\"]</code> is a list with one item per command, in the order they were sent.",
            "<code>[-1]</code> is the last item in a list.",
        ),
        setup="import requests\n\n" + RUN,
        given={"Already set for you": "run(host, cmds)\n# sends a list of show commands\n# to a switch, returns the answer",
               "What each command gives": '"show version":\n  {"version": "4.30.5M", ...}\n"show hostname":\n  {"hostname": "leaf2", ...}'},
        code='answer = run("leaf2", ["show hostname", "show version"])\nprint(answer["result"][-1]["version"])',
        options=["4.30.5M", "leaf2", "KeyError", "2"],
        answer=0,
    ),
    Code(
        id="apis-quiz-code",
        prompt=(
            "Finish <code>names_at(site)</code>: it <b>returns</b> the names of <b>all</b> devices at a site, in the order the controller gives them. "
            "The address is <code>/devices</code> with the filter <code>site</code>. It sends 3 devices per page: they're under <code>results</code>, and the next page's address is "
            "under <code>next</code> (<code>None</code> on the last page). For dc1 it should return <code>[\"spine1\", \"leaf1\", \"leaf2\", \"leaf3\"]</code>."
        ),
        note=rules(
            "Send <code>headers=HEADERS</code> with every request, since each one needs the token.",
            "The first address can include the filter: <code>f\"{API}/devices?site={site}\"</code>. The <code>next</code> address already has it.",
            "<code>while url:</code> repeats until <code>url</code> is <code>None</code>. " + JSON,
        ),
        starter=STARTER,
        solution=STARTER.replace("    # your code here\n", BODY),
        checks='check("dc1, over two pages", names_at("dc1"), ["spine1", "leaf1", "leaf2", "leaf3"])\ncheck("dc2", names_at("dc2"), ["leaf4", "oob1", "spine2"])\n',
        hints=[
            'Start with url = f"{API}/devices?site={site}", then loop with while url:',
            'In the loop: data = requests.get(url, headers=HEADERS, timeout=5).json(), then add each dev["name"] from data["results"].',
            'End the loop with url = data["next"]',
        ],
    ),
]
