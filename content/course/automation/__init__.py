"""Automation: the boss labs. Real tasks with files, unlocked once Core is done."""
from course.automation.labs import LABS
from pfpp.schema import Unit

AUTOMATION = Unit(id="automation", title="Automation", host="auto-01", lessons=[], labs=LABS)
