"""The course. Units appear on the skill map bottom to top: Access first."""
from course.access import ACCESS
from course.automation import AUTOMATION
from course.core import CORE
from course.distribution import DISTRIBUTION
from course.incidents import INCIDENTS
from course.recall import DRILLS
from course.rewrites import REWRITES
from pfpp.schema import Course

COURSE = Course(
    version=1,
    units=[
        ACCESS,
        DISTRIBUTION,
        CORE,
        AUTOMATION,
    ],
    drills=DRILLS,
    drills_unlock_after="access",
    rewrites=REWRITES,
    incidents=INCIDENTS,
    incidents_unlock_after="access",
)
