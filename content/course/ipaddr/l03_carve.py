"""IP addresses lesson 3: usable hosts, splitting a block into subnets, next()."""
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, Reorder, SpotBug, TapFill, Variant
from pfpp.text import rules

HOSTS = "<code>net.hosts()</code> gives the usable addresses in order. It leaves out the network and broadcast addresses."
SUBNETS = "<code>net.subnets(new_prefix=26)</code> splits the network into /26s, in order."

PLAN_STARTER = '''import ipaddress

block = ipaddress.ip_network("10.20.0.0/22")
vlans = ["users", "voice", "printers"]

plan = {}
# your loop here

for name, info in plan.items():
    print(name, info)
'''
PLAN_LOOP = '''for name, net in zip(vlans, block.subnets(new_prefix=24)):
    gateway = list(net.hosts())[0]
    plan[name] = {"subnet": str(net), "gateway": str(gateway)}
'''

LESSON = Lesson(
    id="ipaddress-l03",
    title="Carve up a block",
    minutes=9,
    steps=[
        Explain(
            id="ipaddress-l03-explain",
            body=(
                "<p>Two methods do most address planning:</p>"
                "<ul><li><code>net.hosts()</code> goes through the usable addresses, leaving out network and broadcast.</li>"
                "<li><code>net.subnets(new_prefix=26)</code> splits the network into /26s.</li></ul>"
                "<p>Both hand out values one at a time, so a huge block doesn't fill your memory. Loop over them, or wrap them in "
                "<code>list()</code> to get a real list you can index and count.</p>"
            ),
            example=(
                "import ipaddress\n\n"
                'net = ipaddress.ip_network("10.0.0.0/29")\n'
                "hosts = list(net.hosts())\n"
                "print(len(hosts), hosts[0], hosts[-1])\n"
                "for sub in net.subnets(new_prefix=30):\n"
                "    print(sub)\n"
            ),
        ),
        Predict(
            id="ipaddress-l03-predict",
            prompt="What does this print?",
            note=rules(SUBNETS, "A /24 has 256 addresses, and a /26 has 64.", "<code>len()</code> counts the items in a list."),
            code='import ipaddress\nnet = ipaddress.ip_network("10.1.0.0/24")\nsubs = list(net.subnets(new_prefix=26))\nprint(len(subs))',
            options=["4", "2", "26", "64"],
            answer=0,
        ),
        TapFill(
            id="ipaddress-l03-tap",
            prompt="Fill the blanks so it prints the first usable address, 10.5.0.1, then the last usable address, 10.5.0.254",
            note=rules(
                HOSTS,
                SUBNETS.replace("26", "25"),
                "<code>[0]</code> is the first item in a list, <code>[1]</code> the second and <code>[-1]</code> the last.",
            ),
            code='import ipaddress\nnet = ipaddress.ip_network("10.5.0.0/24")\nusable = list(net.{0}())\nprint(usable[{1}])\nprint(usable[{2}])',
            tokens=["hosts", "subnets", "0", "1", "-1"],
            answer=["hosts", "0", "-1"],
        ),
        SpotBug(
            id="ipaddress-l03-bug",
            prompt="This should print the first usable address, 10.5.0.1. It crashes with a TypeError on one line. Tap the broken line.",
            note=rules(
                "<code>net.hosts()</code> hands out addresses one at a time. It isn't a list, so it can't be indexed with <code>[ ]</code>.",
                "<code>list(...)</code> collects everything into a list.",
            ),
            code='import ipaddress\nnet = ipaddress.ip_network("10.5.0.0/24")\ngateway = net.hosts()[0]\nprint(gateway)',
            bug_line=2,
            fixed_line="gateway = list(net.hosts())[0]",
            explanation="Wrap hosts() in list() before asking for item 0.",
        ),
        Explain(
            id="ipaddress-l03-explain-zip",
            body=(
                "<p><code>zip(a, b)</code> walks two things side by side and stops when the shorter one runs out. "
                "That's perfect for handing out subnets: names on one side, subnets on the other.</p>"
                "<p>When you only want the <b>first</b> value, <code>next(net.hosts())</code> takes one without building the whole list.</p>"
            ),
            example=(
                "import ipaddress\n\n"
                'block = ipaddress.ip_network("10.9.0.0/24")\n'
                'for name, sub in zip(["link1", "link2"], block.subnets(new_prefix=31)):\n'
                "    print(name, sub)\n"
                "print(next(block.hosts()))\n"
            ),
        ),
        Reorder(
            id="ipaddress-l03-reorder",
            prompt="Put the lines in order so it prints: a 10.0.0.0/25, then b 10.0.0.128/25",
            note=rules(
                SUBNETS.replace("26", "25"),
                "<code>zip(a, b)</code> pairs up the first items, then the second items, and so on.",
                "The indented line belongs inside the loop.",
            ),
            lines=[
                "import ipaddress",
                'net = ipaddress.ip_network("10.0.0.0/24")',
                "halves = net.subnets(new_prefix=25)",
                'for name, sub in zip(["a", "b"], halves):',
                "    print(name, sub)",
            ],
        ),
        AnotherWay(
            id="ipaddress-l03-another",
            prompt="Different ways to pick the first usable address as the gateway. Which ones give the same gateway?",
            note=rules(
                HOSTS,
                "<code>next(...)</code> takes the first value. <code>list(...)[0]</code> does too, after collecting them all.",
                "<code>net.network_address</code> is the very first address, before the usable ones. Adding 1 gives the next address.",
            ),
            setup='import ipaddress\nnet = ipaddress.ip_network("10.5.0.0/24")',
            target="gateway",
            reference="gateway = list(net.hosts())[0]",
            variants=[
                Variant(code="gateway = next(net.hosts())", same=True,
                        why="Takes just the first usable address, without building a list of 254."),
                Variant(code="gateway = net.network_address + 1", same=True,
                        why="The address after 10.5.0.0 is 10.5.0.1, the first usable one here."),
                Variant(code="gateway = net.network_address", same=False,
                        why="That's 10.5.0.0, the network itself."),
            ],
            when_to_use="next() is the neatest. Use list() when you need several of the addresses.",
        ),
        Code(
            id="ipaddress-l03-code",
            prompt=(
                "Give each name in <code>vlans</code> its own <b>/24</b> from <code>block</code>, in order. Build <code>plan</code>: a dict from the VLAN name to a "
                "dict with <code>subnet</code> and <code>gateway</code>, both as <b>text</b>. The gateway is the first usable address. "
                "The first entry should be <code>\"users\": {\"subnet\": \"10.20.0.0/24\", \"gateway\": \"10.20.0.1\"}</code>."
            ),
            note=rules(
                "<code>block.subnets(new_prefix=24)</code> gives the /24s in order, and <code>zip(vlans, ...)</code> pairs each name with one.",
                "<code>next(net.hosts())</code> or <code>list(net.hosts())[0]</code> is the first usable address.",
                "<code>str()</code> turns a network or an address into text.",
            ),
            starter=PLAN_STARTER,
            solution=PLAN_STARTER.replace("# your loop here\n", PLAN_LOOP),
            checks=(
                'check("users", plan.get("users"), {"subnet": "10.20.0.0/24", "gateway": "10.20.0.1"})\n'
                'check("voice", plan.get("voice"), {"subnet": "10.20.1.0/24", "gateway": "10.20.1.1"})\n'
                'check("printers", plan.get("printers"), {"subnet": "10.20.2.0/24", "gateway": "10.20.2.1"})\n'
                'check("three VLANs and no more", len(plan), 3)\n'
            ),
            hints=[
                "Pair names with subnets: for name, net in zip(vlans, block.subnets(new_prefix=24)):",
                "Inside the loop: gateway = next(net.hosts())",
                'plan[name] = {"subnet": str(net), "gateway": str(gateway)}',
            ],
            alternatives=[PLAN_STARTER.replace("# your loop here\n", PLAN_LOOP.replace("list(net.hosts())[0]", "next(net.hosts())"))],
        ),
    ],
)
