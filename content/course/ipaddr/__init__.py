"""IP addresses: the ipaddress module. Addresses, networks, hosts and subnets, overlaps."""
from course.ipaddr.l01_addresses import LESSON as L01
from course.ipaddr.l02_networks import LESSON as L02
from course.ipaddr.l03_carve import LESSON as L03
from course.ipaddr.l04_overlaps import LESSON as L04
from course.ipaddr.labs import LABS
from course.ipaddr.quiz import QUIZ
from pfpp.schema import Unit

IPADDR = Unit(id="ipaddress", title="IP addresses", host="ipam-01", lessons=[L01, L02, L03, L04], labs=LABS, quiz=QUIZ)
