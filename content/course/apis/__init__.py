"""APIs: requests, tokens, errors, paging, Arista eAPI and RESTCONF. Runs against content/sim/requests.py."""
from course.apis.l01_get import LESSON as L01
from course.apis.l02_auth import LESSON as L02
from course.apis.l03_errors import LESSON as L03
from course.apis.l04_pages import LESSON as L04
from course.apis.l05_eapi import LESSON as L05
from course.apis.l06_restconf import LESSON as L06
from course.apis.labs import LABS
from course.apis.quiz import QUIZ
from pfpp.schema import Unit

APIS = Unit(id="apis", title="APIs", host="ctrl-01", lessons=[L01, L02, L03, L04, L05, L06], labs=LABS, quiz=QUIZ)
