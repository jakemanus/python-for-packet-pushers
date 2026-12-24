"""The simulated Netmiko behaves like the real one, as far as the lessons use it."""
import pytest

from pfpp.harness import run

LOGIN = 'from netmiko import ConnectHandler\ndev = {"device_type": "arista_eos", "host": HOST, "username": "netops", "password": "lab123"}\n'


def ran(code, host="leaf1"):
    result = run(f"HOST = {host!r}\n" + LOGIN + code, "")
    return result["stdout"].strip() if result["ok"] else result["error"]["type"]


def test_show_commands_return_text():
    assert "4.32.1F" in ran('print(ConnectHandler(**dev).send_command("show version"))')
    assert ran("print(ConnectHandler(**dev).find_prompt())", "10.0.0.12") == "leaf2#"
    assert ran('print(ConnectHandler(**dev).send_command("show nonsense"))') == "% Invalid input"


@pytest.mark.parametrize("host, error", [
    ("leaf3", "NetmikoTimeoutException"), ("nosuch", "NetmikoTimeoutException"), ("leaf4", "NetmikoAuthenticationException"),
])
def test_unreachable_devices_and_bad_logins_raise_like_the_real_library(host, error):
    assert ran("ConnectHandler(**dev)", host) == error


def test_config_changes_show_up_replace_old_values_and_need_saving():
    out = ran(
        'c = ConnectHandler(**dev)\n'
        'c.send_config_set(["interface Ethernet1", "mtu 9214", "shutdown", "ntp server 10.9.9.1"])\n'
        'c.disconnect()\n'
        'c = ConnectHandler(**dev)\n'
        'print(c.send_command("show running-config | section Ethernet1"))\n'
        'print(c.send_command("show running-config | include ntp"))\n'
        'print("ntp" in c.send_command("show startup-config"))\n'
        'c.save_config()\n'
        'print("ntp" in c.send_command("show startup-config"))',
        "leaf2",
    )
    assert out == "interface Ethernet1\n   description spine1-uplink\n   mtu 9214\n   shutdown\nntp server 10.9.9.1\nFalse\nTrue"


def test_no_removes_a_line():
    out = ran('c = ConnectHandler(**dev)\nc.send_config_set("no ntp server 10.9.9.1")\nprint(repr(c.send_command("show run | include ntp")))')
    assert out == "''"


def test_a_closed_connection_cannot_be_used():
    assert ran('with ConnectHandler(**dev) as c:\n    pass\nc.send_command("show version")') == "OSError"


def test_each_run_starts_from_a_fresh_network():
    show = 'print(ConnectHandler(**dev).send_command("show run | include hostname"))'
    ran('ConnectHandler(**dev).send_config_set(["hostname changed"])')
    assert ran(show) == "hostname leaf1"
