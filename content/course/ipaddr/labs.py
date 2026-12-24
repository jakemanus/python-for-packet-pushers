"""IP addresses boss lab: a small IPAM audit and link allocator."""
from pfpp.schema import Lab

LINKS = """link,prefix,a_side,b_side
leaf1-spine1,10.255.0.0/31,10.255.0.0,10.255.0.1
leaf1-spine2,10.255.0.2/31,10.255.0.2,10.255.0.3
leaf2-spine1,10.255.0.4/31,10.255.0.4,10.255.0.7
leaf2-spine2,10.255.0.8/31,10.255.0.8,10.255.0.9
leaf3-spine1,10.255.0.300/31,10.255.0.12,10.255.0.13
"""

LABS = [
    Lab(
        id="lab-ipaddress-links",
        title="Fabric links: audit, then allocate",
        prompt="""<p><code>links.csv</code> lists the point-to-point links in a fabric. Each row has the link's name, its <b>/31</b> prefix, and the address on each side. The first line is a header.</p>
<p><code>audit(text)</code> takes the file's text and returns a list of <code>(link, problem)</code> tuples in file order. The problem is one of two texts:</p>
<ul><li><code>"bad prefix"</code>: the prefix isn't a valid network. Don't check its addresses.</li>
<li><code>"wrong side"</code>: the prefix is fine, but <code>a_side</code> or <code>b_side</code> isn't inside it.</li></ul>
<p>Rows with no problem are left out.</p>
<p><code>next_links(text, pool, count)</code> returns a list of the first <code>count</code> free /31s inside <code>pool</code>, as text, lowest first.
A /31 is free when it doesn't overlap any <b>valid</b> prefix in the file. For example, <code>next_links(text, "10.255.0.0/24", 2)</code> returns
<code>["10.255.0.6/31", "10.255.0.10/31"]</code>.</p>
<p>Useful pieces: <code>ipaddress.ip_network(text)</code> raises <code>ValueError</code> for a bad prefix, <code>addr in net</code> checks an address, <code>net.subnets(new_prefix=31)</code> splits a network and <code>a.overlaps(b)</code> compares two.</p>""",
        files={"links.csv": LINKS},
        starter='''import ipaddress


def audit(text):
    problems = []
    # your code here
    return problems


def next_links(text, pool, count):
    # your code here
    return []


text = open("links.csv").read()
for problem in audit(text):
    print(problem)
print(next_links(text, "10.255.0.0/24", 2))
''',
        solution='''import ipaddress


def audit(text):
    problems = []
    for line in text.splitlines()[1:]:
        link, prefix, a_side, b_side = line.split(",")
        try:
            net = ipaddress.ip_network(prefix)
        except ValueError:
            problems.append((link, "bad prefix"))
            continue
        for side in [a_side, b_side]:
            if ipaddress.ip_address(side) not in net:
                problems.append((link, "wrong side"))
                break
    return problems


def next_links(text, pool, count):
    used = []
    for line in text.splitlines()[1:]:
        try:
            used.append(ipaddress.ip_network(line.split(",")[1]))
        except ValueError:
            continue
    free = []
    for net in ipaddress.ip_network(pool).subnets(new_prefix=31):
        if len(free) == count:
            break
        if not any(net.overlaps(u) for u in used):
            free.append(str(net))
    return free


text = open("links.csv").read()
for problem in audit(text):
    print(problem)
print(next_links(text, "10.255.0.0/24", 2))
''',
        checks='''text = open("links.csv").read()
check("audit", audit(text), [("leaf2-spine1", "wrong side"), ("leaf3-spine1", "bad prefix")])
check("next two links", next_links(text, "10.255.0.0/24", 2), ["10.255.0.6/31", "10.255.0.10/31"])
check("the first four", next_links(text, "10.255.0.0/24", 4), ["10.255.0.6/31", "10.255.0.10/31", "10.255.0.12/31", "10.255.0.14/31"])
check("a pool that runs out", next_links(text, "10.255.0.4/30", 5), ["10.255.0.6/31"])
''',
        hints=[
            "Skip the header with <code>text.splitlines()[1:]</code>, then <code>link, prefix, a_side, b_side = line.split(\",\")</code>.",
            "Wrap <code>ip_network(prefix)</code> in <code>try</code> / <code>except ValueError</code>. Report a wrong side only once per link, even if both are wrong.",
            "For the second function, first collect the valid prefixes in a list. Then loop over the pool's /31s, skip any that overlap one of them, and stop once you have <code>count</code>.",
        ],
    ),
]
