"""Core: configs and JSON. Interface context, requirements, bad input, debugging, JSON, nested JSON, inventories."""
from course.core.l01_configs import LESSON as L01
from course.core.l02_requirements import LESSON as L02
from course.core.l03_bad_input import LESSON as L03
from course.core.l04_five_bugs import LESSON as L04
from course.core.l05_json import LESSON as L05
from course.core.l06_nested_json import LESSON as L06
from course.core.l07_json_lists import LESSON as L07
from course.core.quiz import QUIZ
from pfpp.schema import Unit

CORE = Unit(id="core", title="Core", host="core-01", lessons=[L01, L02, L03, L04, L05, L06, L07], quiz=QUIZ)
