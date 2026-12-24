import { describe, expect, it } from 'vitest'
import { daily } from './daily'
import { type ProgressEvent, progress } from './engine'
import { type IncidentOutline, incident } from './incident'

const course: IncidentOutline = {
  units: [{ id: 'access', lessons: [{ id: 'a1' }] }, { id: 'distribution', lessons: [{ id: 'd1' }] }],
  incidents: [{ id: 'inc-a' }, { id: 'inc-b' }, { id: 'inc-c' }],
  incidentsUnlockAfter: 'access',
}
const accessDone: ProgressEvent = { id: 'l', type: 'lesson_completed', at: '2026-12-01T12:00:00Z', lessonId: 'a1' }
const closed = (id: string, day: string, extra: { incidentId?: string; help?: 'answer'; at?: string } = {}): ProgressEvent => ({
  id, type: 'incident_completed', at: extra.at ?? `${day}T12:00:00Z`, day, incidentId: extra.incidentId ?? 'inc-a', ...(extra.help && { help: extra.help }),
})
const at = (iso: string, events: ProgressEvent[] = [accessDone], tz = 'UTC') => incident(course, events, new Date(iso), tz)

describe('the daily incident pick', () => {
  it('depends only on the local day: same all day, whatever the learner has done', () => {
    const morning = at('2026-12-24T00:01:00Z')
    expect(at('2026-12-24T23:59:00Z')?.id).toBe(morning?.id)
    expect(at('2026-12-24T12:00:00Z', [])?.id).toBe(morning?.id)
    expect(at('2026-12-24T12:00:00Z', [accessDone, closed('i', '2026-12-23')])?.id).toBe(morning?.id)
  })

  it('goes through every ticket before repeating one, across a year end', () => {
    const days = ['2026-12-30', '2026-12-31', '2027-01-01', '2027-01-02']
    const ids = days.map((d) => at(`${d}T12:00:00Z`)?.id)
    expect(new Set(ids.slice(0, 3)).size).toBe(3)
    expect(ids[3]).toBe(ids[0])
  })

  it('changes at local midnight, not UTC midnight', () => {
    const tz = 'America/Chicago' // UTC-6 in December
    expect(at('2026-12-25T05:59:00Z', [accessDone], tz)?.day).toBe('2026-12-24')
    expect(at('2026-12-25T06:00:00Z', [accessDone], tz)?.day).toBe('2026-12-25')
  })

  it('there is none when the course has no tickets', () => {
    expect(incident({ ...course, incidents: [] }, [], new Date(), 'UTC')).toBeNull()
  })
})

describe('incident status', () => {
  it('is locked until the unit it needs is done, by lessons or by testing out', () => {
    expect(at('2026-12-24T12:00:00Z', [])?.status).toBe('locked')
    expect(at('2026-12-24T12:00:00Z')?.status).toBe('open')
    const testedOut: ProgressEvent = { id: 't', type: 'unit_tested_out', at: '2026-12-01T12:00:00Z', unitId: 'access' }
    expect(at('2026-12-24T12:00:00Z', [testedOut])?.status).toBe('open')
  })

  it('is closed for the rest of the day once solved, and a new one opens tomorrow', () => {
    const events = [accessDone, closed('i', '2026-12-24')]
    expect(at('2026-12-24T23:00:00Z', events)?.status).toBe('closed')
    expect(at('2026-12-25T00:01:00Z', events)?.status).toBe('open')
  })

  it("finishing yesterday's ticket after midnight leaves today's open", () => {
    const events = [accessDone, closed('i', '2026-12-23', { at: '2026-12-24T00:05:00Z' })]
    expect(at('2026-12-24T00:06:00Z', events)?.status).toBe('open')
  })
})

describe('incident XP', () => {
  const xp = (...events: ProgressEvent[]) => progress(course, events).xp
  it('is 25, or half (rounded down) when the answer was shown', () => {
    expect(xp(closed('i', '2026-12-24'))).toBe(25)
    expect(xp(closed('i', '2026-12-24', { help: 'answer' }))).toBe(12)
  })

  it('counts once a day even if two offline devices both solved it, and again when a ticket comes back on a later day', () => {
    expect(xp(closed('phone', '2026-12-24'), closed('pc', '2026-12-24'))).toBe(25)
    expect(xp(closed('i', '2026-12-24'), closed('j', '2026-12-27'))).toBe(50)
  })

  it('counts toward the daily goal', () => {
    expect(daily([closed('i', '2026-12-24')], new Date('2026-12-24T13:00:00Z'), 'UTC').today.xp).toBe(25)
  })
})
