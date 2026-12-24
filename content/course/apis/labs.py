"""APIs boss lab: compare what the controller says with what the switches say."""
from course.apis.common import RUN
from pfpp.schema import Lab

START = 'import requests\n\nAPI = "https://controller.lab.example/api"\n\n\n' + RUN

LABS = [
    Lab(
        id="lab-apis-drift",
        title="Version drift: controller vs reality",
        prompt="""<p>The controller says which software version every device <b>should</b> run. The switches know what they <b>actually</b> run. Find the differences. The controller and switches are simulated.</p>
<p><code>get_leaves(token)</code> returns a list of the controller's devices (dicts) whose role is <code>leaf</code> and status is <code>active</code>. Ask <code>/devices</code>, which takes the filters
<code>role</code> and <code>status</code> and wants the header <code>Authorization: Token ...</code>, with the token in place of the dots. Answers come in pages: the devices are under <code>results</code>, and <code>next</code> is the next page's address, or <code>None</code>
on the last page. Each device has a <code>name</code> and an <code>os_version</code>. If the token is refused, let <code>raise_for_status()</code> raise its error.</p>
<p><code>drift(devices)</code> takes a list of those dicts and returns a dict with an entry only for devices with a problem:</p>
<ul><li>a different version: <code>"runs 4.30.5M, should run 4.32.1F"</code></li>
<li>no answer, or any other failed request: <code>"unreachable"</code></li></ul>
<p>The helper <code>run(host, cmds)</code> is written for you. It sends show commands to a switch and returns the answer. For <code>show version</code>, the version is at
<code>answer["result"][0]["version"]</code>. When the request fails it raises a <code>requests.exceptions.RequestException</code>.</p>
<p>The token is in <code>token.txt</code>.</p>""",
        files={"token.txt": "lab-token\n"},
        starter=START + '''

def get_leaves(token):
    # your code here
    return []


def drift(devices):
    problems = {}
    # your code here
    return problems


token = open("token.txt").read().strip()
leaves = get_leaves(token)
print([d["name"] for d in leaves])
print(drift(leaves))
''',
        solution=START + '''

def get_leaves(token):
    headers = {"Authorization": f"Token {token}"}
    url = f"{API}/devices?role=leaf&status=active"
    leaves = []
    while url:
        r = requests.get(url, headers=headers, timeout=5)
        r.raise_for_status()
        data = r.json()
        leaves.extend(data["results"])
        url = data["next"]
    return leaves


def drift(devices):
    problems = {}
    for dev in devices:
        try:
            answer = run(dev["name"], ["show version"])
        except requests.exceptions.RequestException:
            problems[dev["name"]] = "unreachable"
            continue
        actual = answer["result"][0]["version"]
        if actual != dev["os_version"]:
            problems[dev["name"]] = f"runs {actual}, should run {dev['os_version']}"
    return problems


token = open("token.txt").read().strip()
leaves = get_leaves(token)
print([d["name"] for d in leaves])
print(drift(leaves))
''',
        checks='''leaves = get_leaves("lab-token")
check("the active leaves", [d["name"] for d in leaves], ["leaf1", "leaf2", "leaf3"])
check("drift", drift(leaves), {"leaf2": "runs 4.30.5M, should run 4.32.1F", "leaf3": "unreachable"})
check("drift uses the version it is given", drift([{"name": "leaf1", "os_version": "4.33.0F"}]), {"leaf1": "runs 4.32.1F, should run 4.33.0F"})
try:
    get_leaves("wrong")
    _refused = "no error"
except requests.exceptions.HTTPError:
    _refused = "HTTPError"
check("a refused token raises HTTPError", _refused, "HTTPError")
''',
        hints=[
            "Build the header from the token: <code>headers = {\"Authorization\": f\"Token {token}\"}</code>. Start at <code>f\"{API}/devices?role=leaf&amp;status=active\"</code>.",
            "Loop with <code>while url:</code>, call <code>r.raise_for_status()</code>, add the <code>results</code> and move on to <code>data[\"next\"]</code>.",
            "In <code>drift</code>, put only the <code>run(...)</code> call in a <code>try</code>. On a <code>RequestException</code>, note <code>\"unreachable\"</code> and <code>continue</code>. Then compare the two versions.",
        ],
    ),
]
