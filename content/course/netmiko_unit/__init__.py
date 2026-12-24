"""Netmiko: logging in to devices over SSH. Runs against the simulated fabric in content/sim/netmiko.py."""
from course.netmiko_unit.l01_connect import LESSON as L01
from course.netmiko_unit.l02_many import LESSON as L02
from course.netmiko_unit.l03_errors import LESSON as L03
from course.netmiko_unit.l04_config import LESSON as L04
from course.netmiko_unit.l05_real import LESSON as L05
from course.netmiko_unit.labs import LABS
from course.netmiko_unit.quiz import QUIZ
from pfpp.schema import Unit

NETMIKO = Unit(id="netmiko", title="Netmiko", host="jump-01", lessons=[L01, L02, L03, L04, L05], labs=LABS, quiz=QUIZ)
