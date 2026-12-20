"""Distribution: organising data. Filtering show output, dicts, counting, functions, files, reading errors."""
from course.distribution.l01_filter import LESSON as L01
from course.distribution.l02_dicts import LESSON as L02
from course.distribution.l03_counting import LESSON as L03
from course.distribution.l04_functions import LESSON as L04
from course.distribution.l05_files import LESSON as L05
from course.distribution.l06_debugging import LESSON as L06
from course.distribution.quiz import QUIZ
from pfpp.schema import Unit

DISTRIBUTION = Unit(id="distribution", title="Distribution", host="dist-01", lessons=[L01, L02, L03, L04, L05, L06], quiz=QUIZ)
