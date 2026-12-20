"""Access: the basics. print and variables, strings, lists, loops, if."""
from course.access.l01_print import LESSON as L01
from course.access.l02_strings import LESSON as L02
from course.access.l03_lists import LESSON as L03
from course.access.l04_loops import LESSON as L04
from course.access.l05_if import LESSON as L05
from course.access.quiz import QUIZ
from pfpp.schema import Unit

ACCESS = Unit(id="access", title="Access", host="acc-01", lessons=[L01, L02, L03, L04, L05], quiz=QUIZ)
