"""Distribution lesson 6: read error messages and fix bugs. Migrated from CoreWeave-Prep lessons.py lesson 11."""
from pfpp.schema import Code, Explain, Lesson, Predict, SpotBug

LESSON = Lesson(
    id="dist-l06",
    title="Read error messages and fix bugs",
    minutes=9,
    steps=[
        Explain(
            id="dist-l06-explain",
            body=(
                "<p>Sooner or later you'll have to fix a broken script, yours or a teammate's. Read a traceback <b>from the bottom up</b>: the last line names the error, "
                "the line above it shows the line number and the code that crashed.</p>"
                "<ul><li><code>IndexError</code>: the list is shorter than you thought, often a blank line split into <code>[]</code>.</li>"
                "<li><code>KeyError</code>: that key isn't in the dict. Use <code>.get()</code>.</li>"
                "<li><code>TypeError</code>: mixing text and numbers, like <code>\"3\" + 1</code>.</li>"
                "<li><code>NameError</code>: a typo in a variable name, or used before it was set.</li>"
                "<li><code>ValueError</code>: converting bad text like <code>int(\"routed\")</code>, or unpacking the wrong number of words.</li>"
                "<li><code>SyntaxError</code>: a missing colon, bracket or quote. Look at the line named <i>and the one above it</i>.</li></ul>"
                "<p>The habit that finds most bugs: <code>print(repr(x))</code> just before the crash, then run again.</p>"
            ),
            example=(
                "broken = [\n"
                "    'parts = \"Et1 connected\".split()\\nprint(parts[5])',\n"
                "    'row = {\"port\": \"Et1\"}\\nprint(row[\"status\"])',\n"
                "    'total = \"3\" + 1',\n"
                "    'print(hostnme)',\n"
                "    'int(\"routed\")',\n"
                "]\n"
                "for code in broken:\n"
                "    try:\n"
                "        exec(code)\n"
                "    except Exception as e:\n"
                '        print(type(e).__name__ + ":", e)\n'
            ),
        ),
        Predict(
            id="dist-l06-predict",
            prompt="This catches an error and prints its name. Which one?",
            note=(
                "<ul><li><code>IndexError</code>: a list position that doesn't exist.</li>"
                "<li><code>KeyError</code>: a dict key that doesn't exist.</li>"
                "<li><code>ValueError</code>: the right type but a value that can't be used, such as text that isn't a number given to <code>int()</code>.</li>"
                "<li><code>TypeError</code>: types that don't work together, such as text plus a number.</li>"
                "<li><code>\"\".split()</code> gives an empty list, <code>[]</code>.</li></ul>"
            ),
            code='try:\n    parts = "".split()\n    print(parts[1])\nexcept Exception as e:\n    print(type(e).__name__)',
            options=["IndexError", "KeyError", "ValueError", "TypeError"],
            answer=0,
        ),
        Predict(
            id="dist-l06-predict-2",
            prompt="This catches an error and prints its name. Which one?",
            note=(
                "<ul><li><code>ValueError</code>: the right type but a value that can't be used, such as text that isn't a number given to <code>int()</code>.</li>"
                "<li><code>TypeError</code>: types that don't work together, such as text plus a number.</li>"
                "<li><code>NameError</code>: a variable that was never set.</li>"
                "<li><code>SyntaxError</code>: code Python can't read at all, such as a missing bracket.</li></ul>"
            ),
            code='try:\n    total = "3" + 1\nexcept Exception as e:\n    print(type(e).__name__)',
            options=["TypeError", "ValueError", "NameError", "SyntaxError"],
            answer=0,
        ),
        SpotBug(
            id="dist-l06-bug",
            prompt="This crashes with: NameError: name 'hostnme' is not defined. Tap the broken line.",
            note="<p>A <code>NameError</code> means the code uses a name that was never set. Check the spelling against the line that set it.</p>",
            code='hostname = "leaf1"\nmgmt = "10.0.0.1"\nprint(hostnme, mgmt)',
            bug_line=2,
            fixed_line="print(hostname, mgmt)",
            explanation="A NameError almost always means a typo. Compare the spelling with where the name was set.",
        ),
        Code(
            id="dist-l06-code",
            prompt=(
                "<code>count_down</code> should count the lines whose second word is down, in capitals or not, and skip blank lines. For this <code>log</code> the answer is the number 2. It has <b>three</b> bugs. "
                "Run it, read the error, fix one bug, run again. Repeat until the check passes."
            ),
            starter='def count_down(text):\n    total = "0"\n    for line in text.splitlines():\n        parts = line.split()\n        if parts[1] == "down":\n            total = total + 1\n    return total\n\n\nlog = """Et5 down\n\nEt9 up\nEt2 DOWN"""\n\nprint(count_down(log))\n',
            solution='def count_down(text):\n    total = 0\n    for line in text.splitlines():\n        parts = line.split()\n        if not parts:\n            continue\n        if parts[1].lower() == "down":\n            total = total + 1\n    return total\n\n\nlog = """Et5 down\n\nEt9 up\nEt2 DOWN"""\n\nprint(count_down(log))\n',
            checks='check("count_down", count_down(log), 2)\n',
            hints=[
                "Bug 1: total starts as text, so adding 1 is a TypeError.",
                "Bug 2: the blank line splits into an empty list, so parts[1] is an IndexError. Skip empty lines.",
                "Bug 3: DOWN isn't down. Compare parts[1].lower().",
            ],
        ),
    ],
)
