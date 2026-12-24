"""Pieces shared by the API lessons."""

API = 'API = "https://controller.lab.example/api"\n'
HEADERS = 'HEADERS = {"Authorization": "Token lab-token"}\n'
SETUP = "import requests\n\n" + API + HEADERS

DEVICE = '''{
  "name": "leaf1",
  "role": "leaf",
  "site": "dc1",
  "status": "active",
  "mgmt_ip": "10.0.0.11",
  "os_version": "4.32.1F"
}'''

GET = "<code>requests.get(url)</code> sends the request and gives you the response."
JSON = "<code>r.json()</code> turns the answer into Python dicts and lists."
CODES = "Status codes: 200 is OK, 401 means the login or token was refused, 404 means there's no such thing, and 500 and up means the server has a problem."
RAISE = "<code>r.raise_for_status()</code> does nothing for a good answer, and raises an <code>HTTPError</code> for a status of 400 or more."
TRY = "When a line in <code>try</code> raises an error, Python skips the rest of the <code>try</code> and runs the matching <code>except</code>."

# Arista eAPI helper used from lesson 5 on
RUN = '''def run(host, cmds):
    payload = {
        "jsonrpc": "2.0",
        "method": "runCmds",
        "params": {"version": 1, "cmds": cmds, "format": "json"},
        "id": "1",
    }
    r = requests.post(
        f"https://{host}/command-api",
        json=payload, auth=("netops", "lab123"), timeout=5,
    )
    r.raise_for_status()
    return r.json()
'''
