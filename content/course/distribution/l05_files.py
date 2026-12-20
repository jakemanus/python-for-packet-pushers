"""Distribution lesson 5: read a file, survive bad values. Migrated from CoreWeave-Prep lessons.py lesson 10.

The file lives in setup as an in-memory stand-in for open(), so the lesson runs the same in
Pyodide and in the content validator without touching the disk.
"""
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, SpotBug, Variant

STATUS_TXT = """Port   Name        Status       Vlan
Et1    server-a    connected    10
Et2    server-b    connected    10
Et3    server-c    notconnect   20

Et4    uplink-1    connected    routed
Et5    server-d    errdisabled  20
Et6    server-e    connected    30
Et7    spare       notconnect   1
"""

FILE_SETUP = (
    "import io\n"
    f"_FILES = {{'status.txt': {STATUS_TXT!r}}}\n"
    "def open(name, mode='r'):\n"
    "    return io.StringIO(_FILES[name])\n"
)

LESSON = Lesson(
    id="dist-l05",
    title="Read a file, survive bad values",
    minutes=8,
    steps=[
        Explain(
            id="dist-l05-explain",
            body=(
                "<p>In an interview pad the input is usually a file or a string already there. To read a file:</p>"
                "<pre><code>with open(\"status.txt\") as f:\n    text = f.read()</code></pre>"
                "<p>Now <code>text</code> is one big string and the core pattern applies. <code>with</code> closes the file for you when the block ends.</p>"
                "<p><b>Bad values:</b> <code>int(\"routed\")</code> crashes with <code>ValueError</code>. A <code>try</code> / <code>except</code> catches the "
                "crash and lets you decide what to do instead. Interviewers love asking \"what if the input is bad?\", and this is the answer.</p>"
            ),
            example=(
                "def to_int(value):\n"
                "    try:\n"
                "        return int(value)\n"
                "    except ValueError:\n"
                "        return None\n"
                'print(to_int("10"))\n'
                'print(to_int("routed"))\n'
            ),
        ),
        Predict(
            id="dist-l05-predict",
            prompt="What does this print?",
            code='vlans = []\nfor v in ["10", "routed", "20"]:\n    try:\n        vlans.append(int(v))\n    except ValueError:\n        pass\nprint(vlans)',
            options=["[10, 20]", "[10, None, 20]", "ValueError", "['10', '20']"],
            answer=0,
        ),
        SpotBug(
            id="dist-l05-bug",
            prompt="This should skip the routed port and total the VLAN numbers. It crashes anyway. Tap the broken line.",
            code='total = 0\nfor v in ["10", "routed", "20"]:\n    try:\n        total = total + int(v)\n    except KeyError:\n        pass\nprint(total)',
            bug_line=4,
            fixed_line="    except ValueError:",
            explanation="int(\"routed\") raises ValueError. An except only catches the error type it names.",
        ),
        AnotherWay(
            id="dist-l05-another",
            prompt="with open or open and close. Which ones read the same text?",
            setup=FILE_SETUP,
            target="first",
            reference='with open("status.txt") as f:\n    first = f.read().splitlines()[0]',
            variants=[
                Variant(code='f = open("status.txt")\nfirst = f.read().splitlines()[0]\nf.close()', same=True,
                        why="Works, but if something crashes before close() the file stays open. with closes it for you."),
                Variant(code='with open("status.txt") as f:\n    first = f.readline().strip()', same=True,
                        why="readline() reads just one line, newline included, so strip() tidies it."),
                Variant(code='with open("status.txt") as f:\n    first = f.readline()', same=False,
                        why="readline() keeps the newline at the end, so it isn't quite the same string."),
            ],
            when_to_use="Always reach for with open(...). You'll still see open/close in older scripts.",
        ),
        Code(
            id="dist-l05-code",
            prompt=(
                "Read <code>status.txt</code>. Set <code>port_count</code> to the number of interface lines (not the header, not blank lines). "
                "Set <code>ports</code> to the list of port names (first word of each interface line)."
            ),
            setup=FILE_SETUP,
            starter='with open("status.txt") as f:\n    text = f.read()\n\nport_count = 0\nports = []\n# your loop here\n\nprint(port_count)\nprint(ports)\n',
            solution='with open("status.txt") as f:\n    text = f.read()\n\nport_count = 0\nports = []\nfor line in text.splitlines():\n    if not line.strip() or line.startswith("Port"):\n        continue\n    ports.append(line.split()[0])\nport_count = len(ports)\n\nprint(port_count)\nprint(ports)\n',
            checks='check("port_count", port_count, 7)\ncheck("ports", ports, ["Et1", "Et2", "Et3", "Et4", "Et5", "Et6", "Et7"])\n',
            hints=[
                "Use the skip pattern from the core lesson: skip blank lines and the line that starts with Port.",
                "Append line.split()[0] for every line that's left.",
                "At the end, port_count = len(ports).",
            ],
        ),
    ],
)
