"""A pretend Netmiko, so lessons can log in to devices from a phone with no network.

It copies the small part of the real library the course teaches: same names, same arguments, same
exceptions. Behind it is a tiny Arista-style fabric. Every run starts from a fresh fabric, and config
changes last until the run ends. Standard library only: this file also runs in the browser's Python.
"""
import re

USERNAME = "netops"
PASSWORD = "lab123"


class NetmikoTimeoutException(Exception):
    """The device didn't answer."""


class NetmikoAuthenticationException(Exception):
    """The device answered but refused the login."""


class ReadTimeout(Exception):
    """The device took too long to answer a command."""


NetMikoTimeoutException = NetmikoTimeoutException  # the older spellings still work in the real library
NetMikoAuthenticationException = NetmikoAuthenticationException

_PLATFORMS = ("arista_eos", "cisco_ios", "cisco_nxos", "cisco_xe", "cisco_xr", "juniper_junos", "nokia_srl")
_GLOBAL = ("hostname ", "ntp ", "logging ", "snmp-server ", "ip name-server ", "username ")
_BLOCK = ("interface ", "vlan ", "router bgp ")
_ONE_VALUE = ("description", "mtu", "speed")  # setting these again replaces the old line


class _Device:
    def __init__(self, name, ip, version, config, down=(), peers="", login=PASSWORD, reachable=True):
        self.name, self.ip, self.version, self.down = name, ip, version, down
        self.peers, self.login, self.reachable = peers, login, reachable
        self.blocks = {}  # "" holds the global lines; the others are interface, vlan and router blocks
        self.configure(config.splitlines())
        self.startup = self.running()

    def running(self):
        out = [line for line in self.blocks.get("", [])]
        for head, lines in self.blocks.items():
            if head:
                out += ["!", head] + ["   " + line for line in lines]
        return "\n".join(out)

    def configure(self, lines):
        """Apply config lines. Returns the lines the device rejected."""
        block, rejected = "", []
        for raw in lines:
            line = raw.strip()
            bare = line[3:] if line.startswith("no ") else line
            if not line or line == "!":
                continue
            if line in ("exit", "end"):
                block = ""
            elif line.startswith(_BLOCK):
                block = line
                self.blocks.setdefault(block, [])
            elif bare.startswith(_GLOBAL):
                block = ""
                self._set("", line, bare)
            elif block:
                self._set(block, line, bare)
            else:
                rejected.append(line)
        return rejected

    def _set(self, block, line, bare):
        lines = self.blocks.setdefault(block, [])
        if line != bare:  # "no ..." removes the line it names
            lines[:] = [have for have in lines if not (have + " ").startswith(bare + " ")]
            return
        key = line.split()[0]
        for i, have in enumerate(lines):
            if have == line or (key in _ONE_VALUE and have.split()[0] == key):
                lines[i] = line
                return
        lines.append(line)

    def interfaces_status(self):
        rows = [f"{'Port':<11}{'Name':<18}{'Status':<13}{'Vlan':<9}{'Duplex':<7}{'Speed':<7}Type"]
        for head, lines in self.blocks.items():
            if not head.startswith("interface Ethernet"):
                continue
            port = "Et" + head.split("Ethernet")[1]
            name = next((l.split(None, 1)[1] for l in lines if l.startswith("description ")), "")
            vlan = next((l.split()[-1] for l in lines if l.startswith("switchport access vlan ")), "routed")
            status = "disabled" if "shutdown" in lines else "notconnect" if port in self.down else "connected"
            rows.append(f"{port:<11}{name:<18}{status:<13}{vlan:<9}{'full':<7}{'100G':<7}100GBASE-SR4")
        return "\n".join(rows)

    def section(self, word):
        """Like `| section word`: matching global lines, and whole blocks that mention the word."""
        out = [line for line in self.blocks.get("", []) if word in line]
        for head, lines in self.blocks.items():
            if head and word in "\n".join([head] + lines):
                out += [head] + ["   " + line for line in lines]
        return "\n".join(out)

    def show(self, command):
        command = " ".join(command.split())
        if command == "show version":
            return (
                "Arista DCS-7050SX3-48YC8\n"
                f"Serial number: JPE{sum(map(ord, self.name)) * 7919 % 10**8:08d}\n"
                f"Software image version: {self.version}\n"
                "Architecture: x86_64\n"
                "Uptime: 12 weeks, 3 days, 4 hours and 10 minutes"
            )
        if command == "show hostname":
            return f"Hostname: {self.name}\nFQDN:     {self.name}.lab.example"
        if command == "show interfaces status":
            return self.interfaces_status()
        if command == "show ip bgp summary":
            return self.peers
        if command in ("show running-config", "show run"):
            return self.running()
        if command == "show startup-config":
            return self.startup
        m = re.fullmatch(r"show run(?:ning-config)? \| (include|section) (.+)", command)
        if m and m.group(1) == "include":
            return "\n".join(line for line in self.running().splitlines() if m.group(2) in line)
        if m:
            return self.section(m.group(2))
        return "% Invalid input"


def _leaf(name, ip, version, asn, uplink_mtus, access, ntp, down=(), **kw):
    n = int(name[-1])
    config = [f"hostname {name}"] + [f"ntp server {s}" for s in ntp]
    for i, mtu in enumerate(uplink_mtus, 1):
        config += [f"interface Ethernet{i}", f"description spine{i}-uplink"] + ([f"mtu {mtu}"] if mtu else [])
    for i, (desc, vlan) in enumerate(access, len(uplink_mtus) + 1):
        config += [f"interface Ethernet{i}", f"description {desc}", f"switchport access vlan {vlan}"]
    config += [f"router bgp {asn}"] + [f"neighbor 10.0.{s}.{n * 2} remote-as 65001" for s in (1, 2)]
    peers = "\n".join(
        ["BGP summary information for VRF default", f"Router identifier {ip}, local AS number {asn}",
         f"{'Neighbor':<11}{'V':<3}{'AS':<7}{'MsgRcvd':<9}{'MsgSent':<9}{'InQ':<5}{'OutQ':<6}{'Up/Down':<9}{'State':<8}{'PfxRcd':<8}PfxAcc"]
        + [f"10.0.{s}.{n * 2:<4}{4:<3}{65001:<7}{8123:<9}{8101:<9}{0:<5}{0:<6}{'5d03h':<9}"
           + (f"{'Estab':<8}{42:<8}42" if f"Et{s}" not in down else "Active") for s in (1, 2)]
    )
    return _Device(name, ip, version, "\n".join(config), down=down, peers=peers, **kw)


_FABRIC = [
    _leaf("leaf1", "10.0.0.11", "4.32.1F", 65101, (9214, None), (("server-a", 10), ("server-b", 10)), ("10.9.9.1",), down=("Et4",)),
    _leaf("leaf2", "10.0.0.12", "4.30.5M", 65102, (1500, 9214), (("server-c", 20), ("printer", 30)), (), down=("Et2",)),
    _leaf("leaf3", "10.0.0.13", "4.32.1F", 65103, (9214, 9214), (("server-d", 20),), ("10.9.9.1",), reachable=False),
    _leaf("leaf4", "10.0.0.14", "4.32.1F", 65104, (9214, 9214), (("server-e", 20),), ("10.9.9.1",), login="something-else"),
]
_BY_HOST = {key: d for d in _FABRIC for key in (d.name, d.ip)}


class _Connection:
    def __init__(self, device, host, device_type):
        self._device, self.host, self.device_type = device, host, device_type

    def _live(self):
        if self._device is None:
            raise OSError("Attempt to write data, but there is no active channel.")
        return self._device

    def find_prompt(self):
        return self._live().name + "#"

    def send_command(self, command_string, **options):
        if options.get("use_textfsm") or options.get("use_ttp") or options.get("use_genie"):
            raise NotImplementedError("The practice devices can't parse output for you. On a real network this works.")
        return self._live().show(command_string)

    def send_config_set(self, config_commands=None, **options):
        device = self._live()
        lines = [config_commands] if isinstance(config_commands, str) else list(config_commands or [])
        rejected = device.configure(lines)
        out = ["configure terminal"]
        for line in lines:
            out.append(f"{device.name}(config)#{line}")
            if line.strip() in rejected:
                out.append("% Invalid input")
        return "\n".join(out + [f"{device.name}(config)#end", f"{device.name}#"])

    def save_config(self, *args, **options):
        device = self._live()
        device.startup = device.running()
        return "Copy completed successfully."

    def disconnect(self):
        self._device = None

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.disconnect()


def ConnectHandler(*, device_type, host="", ip="", username="", password="", **options):
    """Log in to one of the practice devices."""
    if device_type not in _PLATFORMS:
        raise ValueError("Unsupported 'device_type' currently supported platforms are: \n" + "\n".join(_PLATFORMS))
    target = host or ip
    device = _BY_HOST.get(target)
    if device is None or not device.reachable:
        raise NetmikoTimeoutException(
            f"TCP connection to device failed.\n\nDevice settings: {device_type} {target}:22")
    if username != USERNAME or password != device.login:
        raise NetmikoAuthenticationException(
            f"Authentication to device failed.\n\nDevice settings: {device_type} {target}:22")
    return _Connection(device, target, device_type)
