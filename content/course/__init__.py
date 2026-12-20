"""The course. Units appear on the skill map bottom to top: Access first."""
from course.access import ACCESS
from course.recall import DRILLS
from pfpp.schema import Course, Unit

COURSE = Course(
    version=1,
    units=[
        ACCESS,
        Unit(id="distribution", title="Distribution", host="dist-01", lessons=[]),
        Unit(id="core", title="Core", host="core-01", lessons=[]),
        Unit(id="automation", title="Automation", host="auto-01", lessons=[]),
    ],
    drills=DRILLS,
    drills_unlock_after="access",
)
