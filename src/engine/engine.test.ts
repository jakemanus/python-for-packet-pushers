import { describe, expect, it } from 'vitest'
import { type ProgressEvent, progress } from './engine'
import type { CourseOutline } from './engine'

// A small course: Access has 2 lessons, Distribution 1, Core none yet.
const course: CourseOutline = {
  units: [
    { id: 'access', lessons: [{ id: 'acc-l01' }, { id: 'acc-l02' }] },
    { id: 'distribution', lessons: [{ id: 'dist-l01' }] },
    { id: 'core', lessons: [] },
  ],
}

let n = 0
const at = '2026-12-20T15:00:00Z'
const answered = (stepId: string, kind: 'tap' | 'code', correct: boolean, firstTry: boolean, lessonId = 'acc-l01'): ProgressEvent => ({
  id: `e${n++}`, type: 'step_answered', at, lessonId, stepId, kind, correct, firstTry,
})
const completed = (lessonId: string): ProgressEvent => ({ id: `e${n++}`, type: 'lesson_completed', at, lessonId })

describe('progress: XP', () => {
  it('starts at zero', () => {
    expect(progress(course, []).xp).toBe(0)
  })

  it('a right tap step is 5 XP, plus half again for first try', () => {
    expect(progress(course, [answered('t1', 'tap', true, false)]).xp).toBe(5)
    expect(progress(course, [answered('t1', 'tap', true, true)]).xp).toBe(8) // 5 * 1.5 rounded up
  })

  it('a right code step is 10 XP, 15 on first try', () => {
    expect(progress(course, [answered('c1', 'code', true, false)]).xp).toBe(10)
    expect(progress(course, [answered('c1', 'code', true, true)]).xp).toBe(15)
  })

  it('using a hint keeps the base XP but loses the first-try bonus', () => {
    expect(progress(course, [{ ...answered('c1', 'code', true, true), help: 'hint' } as ProgressEvent]).xp).toBe(10)
  })

  it('retyping a shown answer earns half the base XP', () => {
    expect(progress(course, [{ ...answered('c1', 'code', true, false), help: 'answer' } as ProgressEvent]).xp).toBe(5)
    expect(progress(course, [{ ...answered('c1', 'code', true, true), help: 'answer' } as ProgressEvent]).xp).toBe(5)
  })

  it('steps whose answer was shown are queued for review', () => {
    const events = [
      { ...answered('c1', 'code', true, false), help: 'answer' } as ProgressEvent,
      { ...answered('c2', 'code', true, true), help: 'hint' } as ProgressEvent,
    ]
    expect(progress(course, events).needsReview).toEqual(new Set(['c1']))
  })

  it('wrong answers cost nothing and earn nothing', () => {
    const events = [answered('t1', 'tap', false, true), answered('t1', 'tap', true, false)]
    expect(progress(course, events).xp).toBe(5)
  })

  it('finishing a lesson adds a 10 XP bonus, only the first time', () => {
    expect(progress(course, [completed('acc-l01')]).xp).toBe(10)
    expect(progress(course, [completed('acc-l01'), completed('acc-l01')]).xp).toBe(10)
  })

  it('counts an event delivered twice (for example by sync) only once', () => {
    const e = answered('c1', 'code', true, true)
    expect(progress(course, [e, e]).xp).toBe(15)
  })
})

describe('progress: lessons and units', () => {
  it('a new learner has Access open and every other unit locked', () => {
    const p = progress(course, [])
    expect(p.units).toEqual({ access: 'current', distribution: 'locked', core: 'locked' })
    expect(p.nextLesson).toEqual({ unitId: 'access', lessonId: 'acc-l01' })
  })

  it('remembers completed lessons and points at the next one', () => {
    const p = progress(course, [completed('acc-l01')])
    expect(p.completedLessons.has('acc-l01')).toBe(true)
    expect(p.nextLesson).toEqual({ unitId: 'access', lessonId: 'acc-l02' })
  })

  it('finishing every lesson in a unit brings up the link to the next one', () => {
    const p = progress(course, [completed('acc-l01'), completed('acc-l02')])
    expect(p.units.access).toBe('done')
    expect(p.units.distribution).toBe('current')
    expect(p.nextLesson).toEqual({ unitId: 'distribution', lessonId: 'dist-l01' })
  })

  it('a unit with no lessons yet stays locked, and nothing is next after the last lesson', () => {
    const p = progress(course, [completed('acc-l01'), completed('acc-l02'), completed('dist-l01')])
    expect(p.units.distribution).toBe('done')
    expect(p.units.core).toBe('locked')
    expect(p.nextLesson).toBeNull()
  })

  it('ignores completions of lessons that are no longer in the course', () => {
    const p = progress(course, [completed('old-lesson')])
    expect(p.completedLessons.size).toBe(0)
  })
})

describe('progress: labs', () => {
  // Core has one lesson; Automation is only labs (the boss challenges).
  const withLabs: CourseOutline = {
    units: [
      { id: 'core', lessons: [{ id: 'core-l01' }] },
      { id: 'automation', lessons: [], labs: [{ id: 'lab-a' }, { id: 'lab-b' }] },
    ],
  }
  const labDone = (labId: string): ProgressEvent => ({ id: `e${n++}`, type: 'lab_completed', at, labId })

  it('a unit of labs stays locked until the unit before it is done', () => {
    const p = progress(withLabs, [])
    expect(p.units.automation).toBe('locked')
    expect(p.nextLab).toBeNull()
  })

  it('opens once the unit before is done, and points at the first lab not yet cleared', () => {
    const p = progress(withLabs, [completed('core-l01'), labDone('lab-a')])
    expect(p.units.automation).toBe('current')
    expect(p.nextLesson).toBeNull()
    expect(p.nextLab).toEqual({ unitId: 'automation', labId: 'lab-b' })
  })

  it('is done when every lab is cleared', () => {
    const p = progress(withLabs, [completed('core-l01'), labDone('lab-a'), labDone('lab-b')])
    expect(p.units.automation).toBe('done')
    expect(p.nextLab).toBeNull()
  })

  it('a lab is 50 XP, only the first time it is cleared', () => {
    expect(progress(withLabs, [labDone('lab-a'), labDone('lab-a')]).xp).toBe(50)
  })

  it('a lab cleared after showing the answer earns half', () => {
    expect(progress(withLabs, [{ ...labDone('lab-a'), help: 'answer' } as ProgressEvent]).xp).toBe(25)
  })
})
