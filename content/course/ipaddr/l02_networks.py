"""IP addresses lesson 2: ip_network and ip_interface. Mask, size, membership, host bits."""
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, SpotBug, TapFill, Variant
from pfpp.text import rules

NET = "<code>ipaddress.ip_network(\"10.1.0.0/24\")</code> turns text into a network."
IN = "<code>addr in net</code> is True when the address is inside the network. Both must be real <code>ipaddress</code> values, not text."

SITE_STARTER = '''import ipaddress

sites = {"dc1": "10.1.0.0/16", "dc2": "10.2.0.0/16", "branch": "10.2.200.0/22"}


def find_sites(ip):
    # your code here
    return []


print(find_sites("10.1.44.7"))
print(find_sites("10.2.201.9"))
'''
SITE_BODY = '''    addr = ipaddress.ip_address(ip)
    found = []
    for name, prefix in sites.items():
        if addr in ipaddress.ip_network(prefix):
            found.append(name)
    return found
'''

LESSON = Lesson(
    id="ipaddress-l02",
    title="Networks: masks, sizes and what's inside",
    minutes=9,
    steps=[
        Explain(
            id="ipaddress-l02-explain",
            body=(
                "<p><code>ipaddress.ip_network(\"10.1.0.0/24\")</code> gives you a <b>network</b>. No more subnet maths by hand:</p>"
                "<ul><li><code>net.netmask</code> and <code>net.prefixlen</code>: the mask, both ways</li>"
                "<li><code>net.network_address</code> and <code>net.broadcast_address</code>: first and last</li>"
                "<li><code>net.num_addresses</code>: how many addresses, counting those two</li>"
                "<li><code>addr in net</code>: True when an address is inside it</li></ul>"
            ),
            example=(
                "import ipaddress\n\n"
                'net = ipaddress.ip_network("10.1.0.0/26")\n'
                "print(net.netmask, net.num_addresses)\n"
                "print(net.broadcast_address)\n"
                'print(ipaddress.ip_address("10.1.0.70") in net)\n'
            ),
        ),
        Predict(
            id="ipaddress-l02-predict",
            prompt="What does this print?",
            note=rules(
                NET,
                "<code>.num_addresses</code> counts every address in it, including the network and broadcast addresses.",
                "A /24 has 256 addresses, and each extra bit in the prefix halves that.",
            ),
            code='import ipaddress\nnet = ipaddress.ip_network("10.1.0.0/27")\nprint(net.num_addresses)',
            options=["32", "30", "27", "64"],
            answer=0,
        ),
        TapFill(
            id="ipaddress-l02-tap",
            prompt="Fill the blanks so it checks whether the host is inside the network, and prints True",
            note=rules(
                "<code>ip_address()</code> takes a single address. <code>ip_network()</code> takes a prefix such as 10.1.0.0/16.",
                "<code>a in b</code> asks if a is inside b. <code>a == b</code> asks if they are equal.",
            ),
            code='import ipaddress\nhost = ipaddress.{0}("10.1.44.7")\nnet = ipaddress.{1}("10.1.0.0/16")\nprint(host {2} net)',
            tokens=["ip_network", "ip_address", "==", "in"],
            answer=["ip_address", "ip_network", "in"],
        ),
        SpotBug(
            id="ipaddress-l02-bug",
            prompt="This should print True, because 10.1.0.5 is inside the network. It crashes with an error instead. Tap the broken line.",
            note=rules(NET, IN, "<code>ipaddress.ip_address(text)</code> turns text into an address."),
            code='import ipaddress\nnet = ipaddress.ip_network("10.1.0.0/24")\nhost = "10.1.0.5"\nprint(host in net)',
            bug_line=2,
            fixed_line='host = ipaddress.ip_address("10.1.0.5")',
            explanation="host is still plain text. Turn it into an address before asking if it's in the network.",
        ),
        Explain(
            id="ipaddress-l02-explain-interface",
            body=(
                "<p>Interface configs say <code>10.1.0.5/24</code>: a host address <b>and</b> a mask. That isn't a network, so "
                "<code>ip_network(\"10.1.0.5/24\")</code> raises <code>ValueError: 10.1.0.5/24 has host bits set</code>.</p>"
                "<p>Use <code>ipaddress.ip_interface</code> for these. It keeps both halves: <code>.ip</code> is the address and "
                "<code>.network</code> is the network it belongs to.</p>"
            ),
            example=(
                "import ipaddress\n\n"
                'intf = ipaddress.ip_interface("10.1.0.5/24")\n'
                "print(intf.ip)\n"
                "print(intf.network)\n"
            ),
        ),
        AnotherWay(
            id="ipaddress-l02-another",
            prompt="Different ways to find the network this interface sits in. Which ones give the same net?",
            note=rules(
                "<code>ip_interface(text)</code> accepts an address with a mask. <code>.network</code> is the network it belongs to, and <code>.ip</code> is the address alone.",
                "<code>ip_network(text)</code> raises a <code>ValueError</code> if the address isn't the first one in the network.",
                "<code>strict=False</code> tells <code>ip_network</code> to round down to the first address instead.",
            ),
            setup='import ipaddress\ntext = "10.1.0.5/24"',
            target="net",
            reference="net = ipaddress.ip_interface(text).network",
            variants=[
                Variant(code="net = ipaddress.ip_network(text, strict=False)", same=True,
                        why="strict=False rounds 10.1.0.5 down to 10.1.0.0, giving 10.1.0.0/24."),
                Variant(code="net = ipaddress.ip_network(text)", same=False,
                        why="ValueError: 10.1.0.5/24 has host bits set."),
                Variant(code="intf = ipaddress.ip_interface(text)\nnet = intf.ip", same=False,
                        why="That's just the address, 10.1.0.5."),
            ],
            when_to_use="Use ip_interface when you also need the address. Use strict=False when you only care about the network.",
        ),
        Code(
            id="ipaddress-l02-code",
            prompt=(
                "Finish <code>find_sites(ip)</code>. It takes an address as text and <b>returns</b> a list of the names in <code>sites</code> whose "
                "network contains it, in the order they appear in <code>sites</code>. If none do, it returns an empty list. "
                "For example, <code>find_sites(\"10.2.201.9\")</code> returns <code>[\"dc2\", \"branch\"]</code>, because both networks contain it."
            ),
            note=rules(
                "<code>ip_address(text)</code> makes an address and <code>ip_network(text)</code> makes a network. <code>addr in net</code> tells you if it's inside.",
                "<code>for name, prefix in sites.items():</code> gives you each name and its prefix text.",
            ),
            starter=SITE_STARTER,
            solution=SITE_STARTER.replace("    # your code here\n    return []\n", SITE_BODY),
            checks='check("in one site", find_sites("10.1.44.7"), ["dc1"])\ncheck("in two", find_sites("10.2.201.9"), ["dc2", "branch"])\ncheck("in none", find_sites("192.168.1.1"), [])\n',
            hints=[
                "Turn ip into an address once, then loop over sites.items().",
                "For each one: if addr in ipaddress.ip_network(prefix): add the name to a list.",
                "Start with found = [], use found.append(name) inside the if, and return found after the loop.",
            ],
            alternatives=[
                SITE_STARTER.replace(
                    "    # your code here\n    return []\n",
                    "    addr = ipaddress.ip_address(ip)\n    return [name for name, prefix in sites.items() if addr in ipaddress.ip_network(prefix)]\n",
                ),
            ],
        ),
    ],
)
