"""Regex boss lab: a mixed syslog file from two vendors."""
from pfpp.schema import Lab

SYSLOG = """Dec 14 02:11:09 leaf1 %LINEPROTO-5-UPDOWN: Line protocol on Interface Ethernet12, changed state to down
Dec 14 02:11:10 leaf1 %BGP-5-ADJCHANGE: neighbor 10.0.0.3 Down Interface flap
Dec 14 02:11:42 leaf1 %LINEPROTO-5-UPDOWN: Line protocol on Interface Ethernet12, changed state to up
Dec 14 02:12:01 leaf1 %BGP-5-ADJCHANGE: neighbor 10.0.0.3 Up
Dec 14 02:15:30 leaf2 %SYS-4-FAN: fan 2 speed low
-- log rotated --
Dec 14 02:20:17 leaf2 %BGP-5-ADJCHANGE: neighbor 10.0.0.7 Down Hold timer expired
Dec 14 02:21:55 leaf2 %BGP-3-NOTIFICATION: sent to neighbor 10.0.0.7 (hold time expired)
Dec 14 02:25:03 leaf1 %BGP-5-ADJCHANGE: neighbor 10.0.0.3 Down Hold timer expired
"""

LABS = [
    Lab(
        id="lab-regex-syslog",
        title="Syslog: why did BGP drop?",
        prompt="""<p><code>syslog.txt</code> is a night of messages from two leaves. Write two functions.</p>
<p><code>parse_syslog(text)</code> returns a list of dicts, one per message, with these keys, all text:</p>
<ul><li><code>time</code>: like <code>"02:11:09"</code></li>
<li><code>host</code>: like <code>"leaf1"</code></li>
<li><code>code</code>: the part between <code>%</code> and the first colon after it, like <code>"BGP-5-ADJCHANGE"</code></li>
<li><code>message</code>: everything after that colon and space</li></ul>
<p>Skip any line that isn't a message, such as <code>-- log rotated --</code>.</p>
<p><code>bgp_downs(rows)</code> takes that list and returns a list of <code>(host, neighbor, reason)</code> tuples, in order, for each
<code>BGP-5-ADJCHANGE</code> message that says a neighbor went <code>Down</code>. The reason is all the text after <code>Down</code>, like
<code>"Hold timer expired"</code>.</p>
<p>Two handy pieces: <code>[^:]+</code> is one or more characters that aren't a colon, and <code>.*</code> is any text up to the end of the line.</p>""",
        files={"syslog.txt": SYSLOG},
        starter='''import re


def parse_syslog(text):
    rows = []
    # your code here
    return rows


def bgp_downs(rows):
    # your code here
    return []


text = open("syslog.txt").read()
rows = parse_syslog(text)
print(len(rows), "messages")
for down in bgp_downs(rows):
    print(down)
''',
        solution='''import re

LINE = re.compile(r"^\\S+ +\\d+ (?P<time>\\S+) (?P<host>\\S+) %(?P<code>[^:]+): (?P<message>.*)$")
DOWN = re.compile(r"neighbor (\\S+) Down (.+)")


def parse_syslog(text):
    rows = []
    for line in text.splitlines():
        m = LINE.search(line)
        if m:
            rows.append(m.groupdict())
    return rows


def bgp_downs(rows):
    downs = []
    for row in rows:
        if row["code"] != "BGP-5-ADJCHANGE":
            continue
        m = DOWN.search(row["message"])
        if m:
            downs.append((row["host"], m.group(1), m.group(2)))
    return downs


text = open("syslog.txt").read()
rows = parse_syslog(text)
print(len(rows), "messages")
for down in bgp_downs(rows):
    print(down)
''',
        checks='''rows = parse_syslog(open("syslog.txt").read())
check("8 messages, the rotated line skipped", len(rows), 8)
check("first message", rows[0] if rows else None, {"time": "02:11:09", "host": "leaf1", "code": "LINEPROTO-5-UPDOWN", "message": "Line protocol on Interface Ethernet12, changed state to down"})
check("BGP downs", bgp_downs(rows), [("leaf1", "10.0.0.3", "Interface flap"), ("leaf2", "10.0.0.7", "Hold timer expired"), ("leaf1", "10.0.0.3", "Hold timer expired")])
check("empty input", parse_syslog(""), [])
''',
        hints=[
            "Start with one pattern for a whole line: month, day, then named groups for time and host, then <code>%</code>, the code, a colon and the message.",
            "The end of the pattern can be <code>%(?P&lt;code&gt;[^:]+): (?P&lt;message&gt;.*)</code>. <code>m.groupdict()</code> then gives you the row.",
            "For the second function, keep rows whose code is <code>BGP-5-ADJCHANGE</code> and search the message with <code>r\"neighbor (\\S+) Down (.+)\"</code>.",
        ],
    ),
]
