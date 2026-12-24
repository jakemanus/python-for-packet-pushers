import { describe, expect, it } from 'vitest'
import { type CourseOutline, type ProgressEvent, progress, ranksIn } from './engine'

const course: CourseOutline = {
  units: [
    { id: 'access', lessons: [{ id: 'a1' }] },
    { id: 'distribution', lessons: [{ id: 'd1' }] },
    { id: 'core', lessons: [{ id: 'c1' }] },
    { id: 'automation', lessons: [{ id: 'x1' }] },
  ],
}
let n = 0
const at = '2026-12-20T15:00:00Z'
const done = (lessonId: string): ProgressEvent => ({ id: `e${n++}`, type: 'lesson_completed', at, lessonId })
const lab = (labId: string): ProgressEvent => ({ id: `e${n++}`, type: 'lab_completed', at, labId })
/** `xp` worth of right code steps (10 each, not first try). */
const xp = (amount: number): ProgressEvent[] =>
  Array.from({ length: amount / 10 }, () => ({
    id: `e${n++}`, type: 'step_answered' as const, at, lessonId: 'a1', stepId: `s${n}`, kind: 'code' as const, correct: true, firstTry: false,
  }))
const rank = (events: ProgressEvent[]) => progress(course, events).rank

describe('ranks', () => {
  it('everyone starts as NOC Tech, with Network Engineer next', () => {
    expect(rank([])).toEqual({ name: 'NOC Tech', next: { name: 'Network Engineer', xp: 500, unit: 'access', labs: 0 } })
  })

  it('Network Engineer needs 500 XP and Access finished: either alone is not enough', () => {
    expect(rank(xp(500)).name).toBe('NOC Tech')
    expect(rank([done('a1')]).name).toBe('NOC Tech')
    expect(rank([done('a1'), ...xp(490)]).name).toBe('Network Engineer') // 490 + 10 lesson bonus
  })

  it('Senior needs 1,500 XP and Distribution', () => {
    expect(rank([done('a1'), done('d1'), ...xp(1480)]).name).toBe('Senior Network Engineer')
    expect(rank([done('a1'), done('d1'), ...xp(1470)]).name).toBe('Network Engineer')
  })

  it('Automation Engineer needs 3,500 XP, Core and 4 labs', () => {
    const base = [done('a1'), done('d1'), done('c1'), ...xp(3300)]
    expect(rank([...base, lab('l1'), lab('l2'), lab('l3')]).name).toBe('Senior Network Engineer')
    const top = rank([...base, lab('l1'), lab('l2'), lab('l3'), lab('l4')]) // 4 labs = 200 XP
    expect(top).toEqual({ name: 'Automation Engineer', next: null })
  })

  describe('beyond Automation Engineer', () => {
    const withUnits = (...ids: string[]): CourseOutline => ({
      units: [...course.units, ...ids.map((id) => ({ id, lessons: [{ id: `${id}1` }] }))],
    })
    const base = [done('a1'), done('d1'), done('c1'), done('x1'), lab('l1'), lab('l2'), lab('l3'), lab('l4')] // 240 XP
    const all = ['regex', 'ipaddress', 'netmiko']
    const rankIn = (c: CourseOutline, events: ProgressEvent[]) => progress(c, events).rank

    it('each new rank needs its unit and its XP', () => {
      const c = withUnits(...all)
      const senior = [...base, done('regex1'), done('ipaddress1')]
      expect(rankIn(c, [...senior, ...xp(5230)]).name).toBe('Automation Engineer') // 5,490
      expect(rankIn(c, [...base, done('regex1'), ...xp(9000)]).name).toBe('Automation Engineer')
      expect(rankIn(c, [...senior, ...xp(5240)]).name).toBe('Senior Automation Engineer')
      expect(rankIn(c, [...senior, done('netmiko1'), ...xp(7720)]).name).toBe('Senior Automation Engineer') // 7,990
      expect(rankIn(c, [...senior, done('netmiko1'), ...xp(7730)])).toEqual({ name: 'Principal Network Engineer', next: null })
    })

    it('a rank only exists once the course has its unit', () => {
      const c = withUnits('regex', 'ipaddress')
      expect(ranksIn(c.units).map((r) => r.name)).toEqual([
        'NOC Tech', 'Network Engineer', 'Senior Network Engineer', 'Automation Engineer', 'Senior Automation Engineer',
      ])
      expect(rankIn(c, [...base, done('regex1'), done('ipaddress1'), ...xp(9000)])).toEqual({ name: 'Senior Automation Engineer', next: null })
    })

    it('stops asking for a unit that is already finished', () => {
      const c = withUnits(...all)
      expect(rankIn(c, [...base, done('regex1'), done('ipaddress1'), ...xp(3300)]).next).toEqual({
        name: 'Senior Automation Engineer', xp: 5500, unit: '', labs: 0,
      })
    })
  })

  it('a lab counts and earns its XP once', () => {
    const p = progress(course, [lab('l1'), lab('l1')])
    expect(p.labsDone).toEqual(new Set(['l1']))
    expect(p.xp).toBe(50)
  })

  it('ranks go in order: XP and units for a higher rank do not skip the one before', () => {
    // Distribution done and lots of XP, but Access not finished
    expect(rank([done('d1'), ...xp(2000)]).name).toBe('NOC Tech')
  })
})
