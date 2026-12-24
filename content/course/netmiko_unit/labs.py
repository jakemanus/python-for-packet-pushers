"""Netmiko boss lab: audit and fix uplink MTU across the simulated fabric."""
from pfpp.schema import Lab

LABS = [
    Lab(
        id="lab-netmiko-mtu",
        title="Fabric MTU: find it, fix it, prove it",
        prompt="""<p>Large packets are being dropped somewhere in the fabric. Every <b>uplink</b> should have <code>mtu 9214</code>. An uplink is an interface whose description contains <code>uplink</code>.
<code>devices.txt</code> lists the devices, one per line. The devices are simulated, so you can't break anything: each run starts again from the same fabric.</p>
<p><code>bad_uplinks(config)</code> takes the text of <code>show running-config</code> and returns a list of the uplinks that need fixing, in order, like <code>["Ethernet2"]</code>.
An uplink with a different MTU, or with no <code>mtu</code> line at all, needs fixing. Other interfaces are left out.</p>
<p><code>fix_fabric(hosts)</code> logs in to each host, sets <code>mtu 9214</code> on each bad uplink, and saves the config if it changed anything. It returns a dict with one entry per host:</p>
<ul><li>a list of the interfaces it fixed, like <code>["Ethernet2"]</code>, or an empty list if there was nothing to do</li>
<li><code>"unreachable"</code> if the device doesn't answer (<code>NetmikoTimeoutException</code>)</li>
<li><code>"login failed"</code> if it refuses the login (<code>NetmikoAuthenticationException</code>)</li></ul>
<p>In the config, each interface looks like this:</p>
<pre><code>interface Ethernet1
   description spine1-uplink
   mtu 9214
!</code></pre>""",
        files={"devices.txt": "leaf1\nleaf2\nleaf3\nleaf4\n"},
        starter='''from netmiko import ConnectHandler
from netmiko import NetmikoTimeoutException, NetmikoAuthenticationException


def login(host):
    return ConnectHandler(
        device_type="arista_eos", host=host,
        username="netops", password="lab123",
    )


def bad_uplinks(config):
    # your code here
    return []


def fix_fabric(hosts):
    report = {}
    # your code here
    return report


hosts = open("devices.txt").read().split()
report = fix_fabric(hosts)
print(report)
''',
        solution='''from netmiko import ConnectHandler
from netmiko import NetmikoTimeoutException, NetmikoAuthenticationException


def login(host):
    return ConnectHandler(
        device_type="arista_eos", host=host,
        username="netops", password="lab123",
    )


def bad_uplinks(config):
    bad = []
    for block in config.split("!"):
        lines = [line.strip() for line in block.strip().splitlines()]
        if not lines or not lines[0].startswith("interface "):
            continue
        is_uplink = any(l.startswith("description ") and "uplink" in l for l in lines)
        if is_uplink and "mtu 9214" not in lines:
            bad.append(lines[0].split()[1])
    return bad


def fix_fabric(hosts):
    report = {}
    for host in hosts:
        try:
            with login(host) as conn:
                bad = bad_uplinks(conn.send_command("show running-config"))
                for intf in bad:
                    conn.send_config_set([f"interface {intf}", "mtu 9214"])
                if bad:
                    conn.save_config()
                report[host] = bad
        except NetmikoTimeoutException:
            report[host] = "unreachable"
        except NetmikoAuthenticationException:
            report[host] = "login failed"
    return report


hosts = open("devices.txt").read().split()
report = fix_fabric(hosts)
print(report)
''',
        checks='''_sample = """hostname x
!
interface Ethernet1
   description spine1-uplink
   mtu 9214
!
interface Ethernet2
   description spine2-uplink
!
interface Ethernet3
   description server-a
   mtu 1500
!
interface Ethernet4
   mtu 1500
   description core-uplink
"""
check("bad_uplinks on a sample config", bad_uplinks(_sample), ["Ethernet2", "Ethernet4"])
check("report: what the first run fixed", report, {"leaf1": ["Ethernet2"], "leaf2": ["Ethernet1"], "leaf3": "unreachable", "leaf4": "login failed"})
_again = fix_fabric(hosts)
check("a second run finds nothing left to fix", [_again.get("leaf1"), _again.get("leaf2")], [[], []])
with login("leaf1") as _c:
    _saved, _run = _c.send_command("show startup-config"), _c.send_command("show running-config")
check("leaf1 Ethernet2 is fixed and saved", bad_uplinks(_saved), [])
check("server ports are untouched", _run.count("mtu 9214"), 2)
with login("leaf2") as _c:
    check("leaf2 Ethernet1 is fixed and saved", "mtu 1500" in _c.send_command("show startup-config"), False)
''',
        hints=[
            "Remember which interface you're under: <code>current = line.split()[1]</code> when a line starts with <code>interface </code>. Or cut the config at each <code>!</code> with <code>config.split(\"!\")</code> and look at one block at a time.",
            "A block is a bad uplink when it has <code>uplink</code> in its description and no <code>mtu 9214</code> line.",
            "In <code>fix_fabric</code>, put the login in a <code>try</code> with two <code>except</code> parts. Send <code>[f\"interface {intf}\", \"mtu 9214\"]</code> for each bad one, then save once.",
        ],
    ),
]
