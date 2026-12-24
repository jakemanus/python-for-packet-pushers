"""Regex: patterns for show output and logs. Search, capture, find every match, match exactly, parse logs."""
from course.regex.l01_search import LESSON as L01
from course.regex.l02_capture import LESSON as L02
from course.regex.l03_findall import LESSON as L03
from course.regex.l04_exact import LESSON as L04
from course.regex.l05_logs import LESSON as L05
from course.regex.labs import LABS
from course.regex.quiz import QUIZ
from pfpp.schema import Unit

REGEX = Unit(id="regex", title="Regex", host="log-01", lessons=[L01, L02, L03, L04, L05], labs=LABS, quiz=QUIZ)
