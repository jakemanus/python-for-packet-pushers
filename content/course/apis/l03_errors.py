"""APIs lesson 3: HTTP errors, timeouts and unreachable servers."""
from course.apis.common import API, HEADERS, RAISE, SETUP, TRY
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, SpotBug, TapFill, Variant
from pfpp.text import rules

SET = {"Already set for you": SETUP.strip()}
KINDS = rules(
    "<code>requests.exceptions.Timeout</code>: no answer in time",
    "<code>requests.exceptions.ConnectionError</code>: couldn't connect at all, for example a wrong name",
    "<code>requests.exceptions.HTTPError</code>: an answer came back, but it was a 4xx or 5xx. Only <code>raise_for_status()</code> raises this one.",
)
HTTP = "<code>requests.exceptions.HTTPError</code> is what <code>raise_for_status()</code> raises."
PARENT = "<code>requests.exceptions.RequestException</code> covers every error the requests library raises: timeouts, failed connections and HTTP errors."
CTIME = "<code>requests.exceptions.Timeout</code> means no answer in time. <code>requests.exceptions.ConnectionError</code> means it couldn't connect at all."

STARTER = "import requests\n\n" + API + HEADERS + '''

def fetch(url):
    r = requests.get(url, headers=HEADERS, timeout=5)
    # your code here
    return r.json()


print(fetch(f"{API}/devices/leaf1"))
print(fetch(f"{API}/devices/leaf99"))
print(fetch("https://no-such-controller/api/devices"))
'''
SOLVED = STARTER.replace(
    "    r = requests.get(url, headers=HEADERS, timeout=5)\n    # your code here\n    return r.json()\n",
    '''    try:
        r = requests.get(url, headers=HEADERS, timeout=5)
        r.raise_for_status()
    except requests.exceptions.RequestException as e:
        print("Request failed:", e)
        return None
    return r.json()
''')

LESSON = Lesson(
    id="apis-l03",
    title="When the API says no, or nothing",
    minutes=9,
    steps=[
        Explain(
            id="apis-l03-explain",
            body=(
                "<p>Requests fail in three different ways, and each raises its own error:</p>" + KINDS +
                "<p>All three are kinds of <code>requests.exceptions.RequestException</code>, so catching that one covers them all.</p>"
                "<p><b>Always set a timeout.</b> Without one, a script can wait forever on a device that never answers.</p>"
            ),
            example=(
                SETUP +
                '\nurls = [f"{API}/devices/leaf99", "https://leaf3/command-api", "https://no-such-host/"]\n'
                "for url in urls:\n"
                "    try:\n"
                "        r = requests.get(url, headers=HEADERS, timeout=5)\n"
                "        r.raise_for_status()\n"
                "    except requests.exceptions.HTTPError:\n"
                '        print("refused with", r.status_code)\n'
                "    except requests.exceptions.Timeout:\n"
                '        print("no answer in time")\n'
                "    except requests.exceptions.ConnectionError:\n"
                '        print("could not connect")\n'
            ),
        ),
        Predict(
            id="apis-l03-predict",
            prompt="The controller answers this request with status 404. What does this print?",
            note=rules(RAISE, HTTP, TRY),
            setup=SETUP, given=SET,
            code='try:\n    r = requests.get(f"{API}/devices/leaf99", headers=HEADERS, timeout=5)\n    print("answered")\n    r.raise_for_status()\n    print("found")\nexcept requests.exceptions.HTTPError:\n    print("error", r.status_code)',
            options=["answered\nerror 404", "answered\nfound", "error 404", "answered\nfound\nerror 404"],
            answer=0,
        ),
        TapFill(
            id="apis-l03-tap",
            prompt="leaf3 never answers. Fill the blanks so the script gives up after 5 seconds and prints: leaf3 is not answering",
            note=rules(
                "<code>timeout=5</code> gives up after 5 seconds. Without it, the script keeps waiting. There is no setting called <code>wait</code>.",
                CTIME.split(". ")[0] + ".", HTTP + " It needs an answer first.",
            ),
            setup=SETUP, given={**SET, "The device": "leaf3 never answers"},
            code='try:\n    requests.get("https://leaf3/command-api", {0}=5)\nexcept requests.exceptions.{1}:\n    print("leaf3 is not answering")',
            tokens=["wait", "timeout", "HTTPError", "Timeout"],
            answer=["timeout", "Timeout"],
        ),
        SpotBug(
            id="apis-l03-bug",
            prompt="The controller answers this with status 503, so it should print: try again later. It prints: report ready. Tap the broken line.",
            note=rules(
                "A status of 503 means the server can't answer right now.",
                "<code>r.status_code</code> is the status as a number. In an <code>if</code>, any number except 0 counts as true.",
                "<code>r.ok</code> is True when the status is below 400, and False otherwise.",
            ),
            setup=SETUP, given=SET,
            code='r = requests.get(f"{API}/reports", headers=HEADERS, timeout=5)\nif r.status_code:\n    print("report ready")\nelse:\n    print("try again later")',
            bug_line=1,
            fixed_line="if r.ok:",
            explanation="503 is a number that isn't 0, so the test always passes. Check r.ok, or compare the status with 200.",
        ),
        AnotherWay(
            id="apis-l03-another",
            prompt="The controller answers this request with status 404. Different ways to check for a good answer. Which ones give the same result?",
            note=rules(
                "<code>r.ok</code> is True when the status is below 400.",
                "<code>r.status_code</code> is the status as a number. 200 means OK.",
                RAISE,
                "A <code>requests.exceptions.RequestException</code> covers an HTTPError too.",
            ),
            setup=SETUP + 'r = requests.get(f"{API}/devices/leaf99", headers=HEADERS, timeout=5)\n',
            given={"Already set for you": (SETUP + 'r = requests.get(f"{API}/devices/leaf99", headers=HEADERS, timeout=5)').strip(), "The answer": "r.status_code is 404"},
            target="result",
            reference='if r.status_code == 200:\n    result = "good"\nelse:\n    result = "bad"',
            variants=[
                Variant(code='result = "good" if r.ok else "bad"', same=True,
                        why="r.ok is False for a 404."),
                Variant(code='try:\n    r.raise_for_status()\n    result = "good"\nexcept requests.exceptions.RequestException:\n    result = "bad"', same=True,
                        why="raise_for_status raises an HTTPError for a 404, and that is a kind of RequestException."),
                Variant(code='if r.status_code != 401:\n    result = "good"\nelse:\n    result = "bad"', same=False,
                        why="It only looks for 401, so a 404 passes as good."),
            ],
            when_to_use="raise_for_status() is hard to forget and gives a clear message. Compare status_code when one status, such as 404, needs its own handling.",
        ),
        Code(
            id="apis-l03-code",
            prompt=(
                "<code>fetch(url)</code> works for leaf1, but gives the error message as if it were a device for leaf99 (a 404), and crashes when it can't connect. "
                "Fix it so it <b>returns</b> the answer as a dict when all goes well. For <b>any</b> failed request, it should print a message of your choice and return <code>None</code>."
            ),
            note=rules(RAISE, PARENT, "<code>except SomeError as e:</code> puts the error in <code>e</code>, so you can print it."),
            starter=STARTER,
            solution=SOLVED,
            checks=(
                'check("leaf1 still works", (fetch(f"{API}/devices/leaf1") or {}).get("mgmt_ip"), "10.0.0.11")\n'
                'check("a 404 gives None", fetch(f"{API}/devices/leaf99"), None)\n'
                'check("no connection gives None", fetch("https://no-such-controller/api/devices"), None)\n'
                'check("no answer in time gives None", fetch("https://leaf3/command-api"), None)\n'
            ),
            hints=[
                "Put the request in a try, and call r.raise_for_status() right after it, inside the try.",
                "except requests.exceptions.RequestException as e: catches all the ways it can fail.",
                "In the except: print(\"Request failed:\", e) and return None. After it: return r.json()",
            ],
        ),
    ],
)
