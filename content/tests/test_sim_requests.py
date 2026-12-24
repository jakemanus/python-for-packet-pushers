"""The simulated requests library behaves like the real one, as far as the lessons use it."""
import pytest

from pfpp.harness import run

API = "https://controller.lab.example/api"
AUTH = 'H = {"Authorization": "Token lab-token"}\n'
YANG = 'Y = {"Accept": "application/yang-data+json", "Content-Type": "application/yang-data+json"}\nA = ("netops", "lab123")\nU = "https://core1/restconf/data/ietf-interfaces:interfaces/interface=GigabitEthernet2"\n'


def ran(code):
    result = run("import requests\n" + code, "")
    return result["stdout"].strip() if result["ok"] else result["error"]["type"]


def test_get_gives_status_and_json():
    assert ran(f'r = requests.get("{API}/status", timeout=5)\nprint(r.status_code, r.ok, r.json()["status"])') == "200 True ok"


def test_a_missing_token_is_401_and_raise_for_status_raises():
    assert ran(f'print(requests.get("{API}/devices").status_code)') == "401"
    assert ran(f'requests.get("{API}/devices").raise_for_status()') == "HTTPError"


def test_pages_link_to_the_next_until_none_and_keep_filters():
    code = AUTH + f'url = "{API}/devices?status=active&limit=2"\nn = []\nwhile url:\n    d = requests.get(url, headers=H).json()\n    n += [x["name"] for x in d["results"]]\n    url = d["next"]\nprint(len(n), "leaf4" in n)'
    assert ran(code) == "6 False"


@pytest.mark.parametrize("call, error", [
    ('requests.get("https://leaf3/command-api", timeout=5)', "ConnectTimeout"),
    ('requests.get("https://nosuch/", timeout=5)', "ConnectionError"),
    ('requests.get("controller/api")', "RequestException"),
    ('requests.get("https://core1/restconf/data/ietf-interfaces:interfaces", auth=("netops", "lab123")).json()', "JSONDecodeError"),
])
def test_failures_raise_what_the_real_library_raises(call, error):
    assert ran(call) == error
    assert ran(f"try:\n    {call}\nexcept requests.exceptions.RequestException:\n    print('caught')") == "caught"


def test_eapi_answers_in_command_order_and_reports_bad_commands_with_status_200():
    body = '{{"jsonrpc": "2.0", "method": "runCmds", "params": {{"version": 1, "cmds": {}, "format": "json"}}, "id": "1"}}'
    post = 'r = requests.post("https://leaf2/command-api", json=' + body + ', auth=("netops", "lab123"), timeout=5)\n'
    assert ran(post.format('["show hostname", "show version"]') + 'print(r.json()["result"][1]["version"])') == "4.30.5M"
    assert ran(post.format('["show nope"]') + 'print(r.status_code, "error" in r.json())') == "200 True"


def test_restconf_patch_changes_the_interface_and_needs_the_right_content_type():
    body = 'json={"ietf-interfaces:interface": {"description": "to spine2"}}'
    after = 'print(r.status_code, requests.get(U, headers=Y, auth=A).json()["ietf-interfaces:interface"]["description"])'
    assert ran(YANG + f"r = requests.patch(U, {body}, headers=Y, auth=A)\n" + after) == "204 to spine2"
    assert ran(YANG + f"print(requests.patch(U, {body}, auth=A).status_code)") == "415"
