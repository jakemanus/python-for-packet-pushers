// The daily incident ticket (spec story 37). Pure: the caller passes the clock and time zone.
import { localDay } from './daily'
import { type CourseOutline, type ProgressEvent, progress } from './engine'

export type IncidentOutline = CourseOutline & {
  incidents: { id: string }[]
  incidentsUnlockAfter: string // unit id
}
export type Incident = {
  id: string
  day: string // YYYY-MM-DD, local
  status: 'locked' | 'open' | 'closed'
}

const DAY_MS = 86_400_000

/** Today's ticket. The pick uses the date alone, so every device shows the same one. */
export function incident(course: IncidentOutline, events: ProgressEvent[], now: Date, timeZone: string): Incident | null {
  if (course.incidents.length === 0) return null
  const day = localDay(now, timeZone)
  const dayNumber = Date.parse(`${day}T00:00:00Z`) / DAY_MS
  const { id } = course.incidents[dayNumber % course.incidents.length]
  const closed = events.some((e) => e.type === 'incident_completed' && e.day === day)
  const unlocked = progress(course, events).units[course.incidentsUnlockAfter] === 'done'
  return { id, day, status: closed ? 'closed' : unlocked ? 'open' : 'locked' }
}
