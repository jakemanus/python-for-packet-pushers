"""IP addresses lesson 4: overlaps, subnet_of, comparing every pair, and collapsing prefixes."""
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, SpotBug, TapFill, Variant
from pfpp.text import rules

OVER = "<code>a.overlaps(b)</code> is True when the two networks share any address."

LONGEST_STARTER = '''import ipaddress

routes = {
    "0.0.0.0/0": "10.255.0.1",
    "10.1.0.0/16": "10.255.0.2",
    "10.1.8.0/24": "10.255.0.3",
}


def next_hop(ip):
    # your code here
    return None


print(next_hop("10.1.8.20"))
print(next_hop("10.1.9.20"))
print(next_hop("8.8.8.8"))
'''
LONGEST_BODY = '''    addr = ipaddress.ip_address(ip)
    best = None
    hop = None
    for prefix, gateway in routes.items():
        net = ipaddress.ip_network(prefix)
        if addr in net and (best is None or net.prefixlen > best.prefixlen):
            best = net
            hop = gateway
    return hop
'''

LESSON = Lesson(
    id="ipaddress-l04",
    title="Overlaps and longest match",
    minutes=10,
    steps=[
        Explain(
            id="ipaddress-l04-explain",
            body=(
                "<p>Overlapping prefixes are a classic outage. Networks can compare themselves:</p>"
                "<ul><li><code>a.overlaps(b)</code>: do they share any address?</li>"
                "<li><code>a.subnet_of(b)</code>: is <b>all</b> of a inside b?</li></ul>"
                "<p>To check a whole list you need every pair once. <code>itertools.combinations(nets, 2)</code> gives you exactly that: "
                "first with second, first with third, second with third.</p>"
            ),
            example=(
                "import ipaddress\n"
                "from itertools import combinations\n\n"
                'texts = ["10.1.0.0/16", "10.1.8.0/24", "10.2.0.0/16"]\n'
                "nets = [ipaddress.ip_network(t) for t in texts]\n"
                "for a, b in combinations(nets, 2):\n"
                "    if a.overlaps(b):\n"
                '        print(a, "overlaps", b)\n'
            ),
        ),
        Predict(
            id="ipaddress-l04-predict",
            prompt="What does this print?",
            note=rules(
                "<code>a.subnet_of(b)</code> is True when all of a is inside b.",
                "10.1.0.0/16 covers 10.1.0.0 to 10.1.255.255. 10.1.8.0/24 covers 10.1.8.0 to 10.1.8.255.",
            ),
            code='import ipaddress\nbig = ipaddress.ip_network("10.1.0.0/16")\nsmall = ipaddress.ip_network("10.1.8.0/24")\nprint(small.subnet_of(big), big.subnet_of(small))',
            options=["True False", "True True", "False True", "False False"],
            answer=0,
        ),
        TapFill(
            id="ipaddress-l04-tap",
            prompt="Fill the blanks so it compares each pair of networks once and prints: 10.0.0.0/24 10.0.0.128/25",
            note=rules(
                "<code>combinations(items, 2)</code> gives every pair once. <code>combinations(items, 1)</code> gives the items one at a time, so there is no b.",
                OVER,
                "<code>a.subnet_of(b)</code> is True only when all of a is inside b. The /25 is half of the /24, so here the order matters.",
            ),
            code='import ipaddress\nfrom itertools import combinations\nnets = [ipaddress.ip_network(t) for t in ["10.0.0.0/24", "10.0.0.128/25", "10.9.0.0/24"]]\nfor a, b in combinations(nets, {0}):\n    if a.{1}(b):\n        print(a, b)',
            tokens=["2", "1", "overlaps", "subnet_of"],
            answer=["2", "overlaps"],
        ),
        SpotBug(
            id="ipaddress-l04-bug",
            prompt=(
                "This should print nothing, because no two networks here overlap. It says each network overlaps itself. Tap the broken line."
            ),
            note=rules(
                OVER + " A network always overlaps itself.",
                "A loop inside a loop goes through every b for each a, including when a and b are the same one.",
                "<code>a != b</code> is True when they are different.",
            ),
            code='import ipaddress\nnets = [ipaddress.ip_network(t) for t in ["10.0.0.0/24", "10.9.0.0/24"]]\nfor a in nets:\n    for b in nets:\n        if a.overlaps(b):\n            print(a, "overlaps", b)',
            bug_line=4,
            fixed_line="        if a != b and a.overlaps(b):",
            explanation="Skip the case where a and b are the same network. combinations(nets, 2) avoids it for you.",
        ),
        Explain(
            id="ipaddress-l04-explain-longest",
            body=(
                "<p>A router picks the <b>most specific</b> route that contains the address: the longest prefix. In Python: loop over the routes, "
                "keep the ones that contain the address, and remember the best so far.</p>"
                "<p><code>net.prefixlen</code> is the number after the slash, as an int, so a bigger number is more specific.</p>"
            ),
            example=(
                "import ipaddress\n\n"
                'addr = ipaddress.ip_address("10.1.8.20")\n'
                "best = None\n"
                'for text in ["10.1.0.0/16", "10.1.8.0/24", "10.2.0.0/16"]:\n'
                "    net = ipaddress.ip_network(text)\n"
                "    if addr in net and (best is None or net.prefixlen > best.prefixlen):\n"
                "        best = net\n"
                "print(best)\n"
            ),
        ),
        AnotherWay(
            id="ipaddress-l04-another",
            prompt="Different ways to pick the most specific network from this list. Which ones give the same best?",
            note=rules(
                "<code>net.prefixlen</code> is the number after the slash. A bigger number means a more specific network.",
                "<code>max(items, key=f)</code> gives the item where f is biggest. <code>min</code> gives the smallest.",
                "<code>lambda n: n.prefixlen</code> is a tiny function that returns n's prefix length.",
                "<code>sorted(items, key=f)</code> puts the smallest first. <code>[-1]</code> is the last item.",
            ),
            setup='import ipaddress\nnets = [ipaddress.ip_network(t) for t in ["10.1.0.0/16", "10.1.8.0/24", "0.0.0.0/0"]]',
            target="best",
            reference="best = nets[0]\nfor net in nets:\n    if net.prefixlen > best.prefixlen:\n        best = net",
            variants=[
                Variant(code="best = max(nets, key=lambda n: n.prefixlen)", same=True,
                        why="max does the \"best so far\" loop for you."),
                Variant(code="best = sorted(nets, key=lambda n: n.prefixlen)[-1]", same=True,
                        why="Sorted shortest prefix first, so the last one is the most specific."),
                Variant(code="best = min(nets, key=lambda n: n.prefixlen)", same=False,
                        why="The smallest prefix length is the default route, 0.0.0.0/0."),
            ],
            when_to_use="max with a key is the usual choice. Keep the loop when you also have to filter or handle an empty list.",
        ),
        Code(
            id="ipaddress-l04-code",
            prompt=(
                "Finish <code>next_hop(ip)</code>. It takes an address as text and <b>returns</b> the next hop (text) of the most specific route in "
                "<code>routes</code> that contains it. The keys of <code>routes</code> are prefixes and the values are next hops. "
                "For example, <code>next_hop(\"10.1.8.20\")</code> returns <code>\"10.255.0.3\"</code>, because the /24 is more specific than the /16."
            ),
            note=rules(
                "<code>addr in net</code> is True when the address is inside the network. Make both with <code>ip_address()</code> and <code>ip_network()</code>.",
                "<code>net.prefixlen</code> is the number after the slash. The biggest one that matches wins.",
                "<code>for prefix, gateway in routes.items():</code> gives each prefix and its next hop.",
            ),
            starter=LONGEST_STARTER,
            solution=LONGEST_STARTER.replace("    # your code here\n    return None\n", LONGEST_BODY),
            checks=(
                'check("the /24 wins", next_hop("10.1.8.20"), "10.255.0.3")\n'
                'check("only the /16 and default match", next_hop("10.1.9.20"), "10.255.0.2")\n'
                'check("default route", next_hop("8.8.8.8"), "10.255.0.1")\n'
                'routes = dict(reversed(list(routes.items())))\n'
                'check("the order of the routes doesn\'t matter", next_hop("10.1.8.20"), "10.255.0.3")\n'
            ),
            hints=[
                "Before the loop, set best = None and hop = None. They remember the best route so far.",
                "In the loop: net = ipaddress.ip_network(prefix), then if addr in net and (best is None or net.prefixlen > best.prefixlen):",
                "Inside that if: best = net and hop = gateway. After the loop: return hop",
            ],
        ),
    ],
)
