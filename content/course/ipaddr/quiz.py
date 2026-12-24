"""IP addresses test-out quiz: pass it to skip the lessons."""
from pfpp.schema import Code, Predict, SpotBug, TapFill
from pfpp.text import rules

FREE_STARTER = '''import ipaddress

pool = ipaddress.ip_network("10.0.8.0/22")
used = ["10.0.8.0/24", "10.0.9.128/25"]

free = []
# your loop here

print(free)
'''

QUIZ = [
    Predict(
        id="ipaddress-quiz-sort",
        prompt="What does this print?",
        note=rules(
            "<code>sorted(items, key=ipaddress.ip_address)</code> compares the items as real addresses, but the list still holds text.",
            "Without a key, text is compared one character at a time.",
        ),
        code='import ipaddress\nips = ["10.0.0.20", "10.0.0.3"]\nprint(sorted(ips, key=ipaddress.ip_address))',
        options=["['10.0.0.3', '10.0.0.20']", "['10.0.0.20', '10.0.0.3']", "ValueError"],
        answer=0,
    ),
    TapFill(
        id="ipaddress-quiz-interface",
        prompt="Fill the blanks so it prints the network this interface address belongs to: 10.1.0.0/24",
        note=rules(
            "<code>ip_interface()</code> accepts an address with a mask, like 10.1.0.5/24. <code>ip_network()</code> raises an error if the address isn't the first in its network.",
            "On an interface, <code>.ip</code> is the address and <code>.network</code> is the network.",
        ),
        code='import ipaddress\nintf = ipaddress.{0}("10.1.0.5/24")\nprint(intf.{1})',
        tokens=["ip_interface", "ip_network", "network", "ip"],
        answer=["ip_interface", "network"],
    ),
    SpotBug(
        id="ipaddress-quiz-text",
        prompt="This should print inside, because 10.1.0.5 is in the network. It prints outside instead. Tap the broken line.",
        note=rules(
            "<code>addr in net</code> is True when the address is inside the network.",
            "A /28 has 16 addresses, a /24 has 256.",
            "<code>[-1]</code> is the last item in a list.",
        ),
        code='import ipaddress\naddr = ipaddress.ip_address("10.1.0.5")\nnets = list(ipaddress.ip_network("10.1.0.0/24").subnets(new_prefix=28))\nnet = nets[-1]\nprint("inside" if addr in net else "outside")',
        bug_line=3,
        fixed_line="net = nets[0]",
        explanation="The last /28 is 10.1.0.240 to 10.1.0.255. The address is in the first one, 10.1.0.0 to 10.1.0.15.",
    ),
    Predict(
        id="ipaddress-quiz-hosts",
        prompt="What does this print?",
        note=rules(
            "<code>.hosts()</code> gives the usable addresses, leaving out the network and broadcast addresses.",
            "<code>[-1]</code> is the last item in a list. A /30 has 4 addresses in total.",
        ),
        code='import ipaddress\nnet = ipaddress.ip_network("10.0.0.0/30")\nprint(list(net.hosts())[-1])',
        options=["10.0.0.2", "10.0.0.3", "10.0.0.1", "10.0.0.0"],
        answer=0,
    ),
    Code(
        id="ipaddress-quiz-code",
        prompt=(
            "Build <code>free</code>: every <b>/24</b> inside <code>pool</code> that doesn't overlap any prefix in <code>used</code>, as text, in order. "
            "The result should be <code>[\"10.0.10.0/24\", \"10.0.11.0/24\"]</code>."
        ),
        note=rules(
            "<code>pool.subnets(new_prefix=24)</code> gives the /24s in order.",
            "<code>a.overlaps(b)</code> is True when two networks share any address. The items in <code>used</code> are text, so make them networks first.",
            "<code>str(net)</code> turns a network into text.",
        ),
        starter=FREE_STARTER,
        solution=FREE_STARTER.replace(
            "# your loop here\n",
            "taken = [ipaddress.ip_network(u) for u in used]\n"
            "for net in pool.subnets(new_prefix=24):\n"
            "    clash = False\n"
            "    for t in taken:\n"
            "        if net.overlaps(t):\n"
            "            clash = True\n"
            "    if not clash:\n"
            "        free.append(str(net))\n",
        ),
        checks='check("free", free, ["10.0.10.0/24", "10.0.11.0/24"])\n',
        hints=[
            "First turn used into networks: taken = [ipaddress.ip_network(u) for u in used]",
            "For each /24, loop over taken and remember whether any of them overlaps.",
            "clash = False before the inner loop, clash = True inside it when net.overlaps(t). Then: if not clash: free.append(str(net))",
        ],
        alternatives=[
            FREE_STARTER.replace(
                "# your loop here\n",
                "taken = [ipaddress.ip_network(u) for u in used]\n"
                "free = [str(n) for n in pool.subnets(new_prefix=24) if not any(n.overlaps(t) for t in taken)]\n",
            ),
        ],
    ),
]
