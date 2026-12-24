"""Lesson 2: clean up a line of text. Migrated from CoreWeave-Prep lessons.py lesson 2."""
from pfpp.schema import AnotherWay, Code, Explain, Lesson, Predict, SpotBug, TapFill, Variant

LESSON = Lesson(
    id="acc-l02",
    title="Clean up a line of text",
    minutes=6,
    steps=[
        Explain(
            id="acc-l02-explain",
            body=(
                "<p>Almost every task starts with a line of CLI output, which is a string. Strings come with tools called "
                "<b>methods</b>, used with a dot: <code>line.strip()</code>.</p>"
                "<ul><li><code>.strip()</code> removes spaces from both ends.</li>"
                "<li><code>.lower()</code> and <code>.upper()</code> change case, handy when one box says <code>Down</code> and another <code>DOWN</code>.</li>"
                "<li><code>.startswith(\"Et\")</code> answers True or False.</li>"
                "<li><code>\"notconnect\" in line</code> asks: is this text anywhere in the line?</li>"
                "<li><code>.split()</code> chops a line into words wherever there are spaces. <code>.split(\",\")</code> chops on commas.</li></ul>"
                "<p>Methods give you a <b>new</b> string and leave the original alone, so save the result: <code>clean = line.strip()</code>. "
                "<code>repr(x)</code> prints a value with its quotes, so you can see hidden spaces.</p>"
            ),
            example=(
                'line = "   Et3   server-a   notconnect   10   "\n'
                "print(repr(line.strip()))\n"
                'print("notconnect" in line)\n'
                "print(line.split())\n"
                'print("10.0.0.1,leaf1,dc1".split(","))\n'
            ),
        ),
        Predict(
            id="acc-l02-predict",
            prompt="What does this print?",
            note="<p><code>.strip()</code> removes spaces from both ends. <code>.lower()</code> makes every letter lowercase. Chained methods run left to right. <code>repr()</code> shows the quotes, so you can see any spaces.</p>",
            code='status = "  Connected "\nprint(repr(status.strip().lower()))',
            options=["'connected'", "'  connected '", "'Connected'", "'CONNECTED'"],
            answer=0,
        ),
        TapFill(
            id="acc-l02-tap",
            prompt="Fill the blanks so words is ['Et1', 'connected'] and ok is True",
            note=(
                "<ul><li><code>.split()</code> chops a string into a list of words, ignoring extra spaces.</li>"
                "<li><code>.strip()</code> removes the outer spaces and gives back one string.</li>"
                "<li><code>a in b</code> is True when text <code>a</code> appears anywhere inside <code>b</code>. <code>a == b</code> is True only when they are identical.</li></ul>"
            ),
            code='line = "  Et1   connected  "\nwords = line.{0}()\nok = "connected" {1} line',
            tokens=["split", "strip", "in", "==", "lower"],
            answer=["split", "in"],
        ),
        SpotBug(
            id="acc-l02-bug",
            prompt="This should print et5, lowercase with no spaces around it. Instead it prints the original text, spaces and all. Tap the broken line.",
            note="<p><code>.strip()</code> removes outer spaces and <code>.lower()</code> makes text lowercase. Neither changes the original string. They hand back a <b>new</b> one, which is lost unless you store it with <code>=</code>.</p>",
            code='raw = "  ET5  "\nraw.strip().lower()\nprint(raw)',
            bug_line=1,
            fixed_line="raw = raw.strip().lower()",
            explanation="Methods return a new string. Without saving the result, raw never changes.",
        ),
        AnotherWay(
            id="acc-l02-another",
            prompt="Chained or one step at a time? Which of these build the same fields?",
            note=(
                "<ul><li><code>.strip()</code> removes spaces from both ends.</li>"
                "<li><code>.split()</code> with nothing in the brackets chops on any run of spaces, and ignores spaces at the ends.</li>"
                "<li><code>.split(\" \")</code> chops at every single space, so two spaces in a row leave an empty string <code>''</code> between them.</li></ul>"
            ),
            setup='line = "  Et3   server-a   notconnect  "',
            target="fields",
            reference="fields = line.strip().split()",
            variants=[
                Variant(code="clean = line.strip()\nfields = clean.split()", same=True,
                        why="The same two steps with a name for the middle value. Easier to print and check while debugging."),
                Variant(code="fields = line.split()", same=True,
                        why="split() with no argument already ignores spaces at the ends, so strip() wasn't needed here."),
                Variant(code='fields = line.split(" ")', same=False,
                        why='split(" ") splits on every single space, so you get empty strings between the words.'),
            ],
            when_to_use="Chaining reads well for two short steps. Use separate variables when you want to print the middle value or the chain gets long.",
        ),
        Code(
            id="acc-l02-code",
            prompt=(
                "<code>raw</code> holds <code>\"  ET5   Connected  \"</code>. Make <code>clean</code> the same text with the outer "
                "spaces gone <b>and</b> all lowercase. Make <code>words</code> the list you get by splitting <code>raw</code>."
            ),
            starter='raw = "  ET5   Connected  "\n\nclean = None   # strip it and lowercase it\nwords = None   # split raw into words\n\nprint(repr(clean))\nprint(words)\n',
            solution='raw = "  ET5   Connected  "\n\nclean = raw.strip().lower()\nwords = raw.split()\n\nprint(repr(clean))\nprint(words)\n',
            checks='check("clean", clean, "et5   connected")\ncheck("words", words, ["ET5", "Connected"])\n',
            hints=[
                "Two methods for clean: strip() for the ends, lower() for the case.",
                "You can chain them: raw.strip().lower() does one, then the other.",
                "words = raw.split()",
            ],
            alternatives=[
                'raw = "  ET5   Connected  "\n\nstripped = raw.strip()\nclean = stripped.lower()\nwords = raw.split()\n\nprint(repr(clean))\nprint(words)\n',
            ],
        ),
    ],
)
