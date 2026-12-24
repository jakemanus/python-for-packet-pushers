import { describe, expect, it } from 'vitest'
import type { ProgressEvent } from '../engine/engine'
import { progress } from '../engine/engine'
import { addStep, moveStep, myLessons, newLesson, newStep } from './drafts'

const saved = (id: string, at: string, title: string): ProgressEvent => ({
  id: `${id}-${at}`, at, type: 'lesson_saved', lessonId: id, lesson: { id, title, steps: [] },
})

describe('my lessons, from the event log', () => {
  it('keeps the latest save of each lesson, whatever order the log is in', () => {
    const lessons = myLessons([saved('a', '2026-12-24T12:00:00Z', 'new'), saved('b', '2026-12-24T11:00:00Z', 'B'), saved('a', '2026-12-24T10:00:00Z', 'old')])
    expect(lessons.map((l) => l.title)).toEqual(['new', 'B'])
  })

  it('leaves out a deleted lesson', () => {
    const gone: ProgressEvent = { id: 'd', at: '2026-12-24T11:00:00Z', type: 'lesson_deleted', lessonId: 'a' }
    expect(myLessons([saved('a', '2026-12-24T10:00:00Z', 'A'), gone])).toEqual([])
  })

  it('earns no XP', () => {
    expect(progress({ units: [] }, [saved('a', '2026-12-24T10:00:00Z', 'A')]).xp).toBe(0)
  })
})

describe('building a draft', () => {
  it('starts with something to explain and something to code', () => {
    expect(newLesson().steps.map((s) => s.type)).toEqual(['explain', 'code'])
  })

  it('gives ids the content rules accept, never the same twice', () => {
    const [a, b] = [newLesson(), newLesson()]
    const ids = [a, b].flatMap((l) => [l.id, ...l.steps.map((s) => s.id)])
    expect(new Set(ids).size).toBe(ids.length)
    for (const id of ids) expect(id).toMatch(/^[a-z0-9][a-z0-9-]*$/)
  })

  it('adds a question before the final code step, and a code step at the end', () => {
    const l = newLesson()
    expect(addStep(l, newStep(l.id, 'predict')).steps.map((s) => s.type)).toEqual(['explain', 'predict', 'code'])
    expect(addStep(l, newStep(l.id, 'code')).steps.map((s) => s.type)).toEqual(['explain', 'code', 'code'])
  })

  it('moves a step, but not past either end', () => {
    const l = newLesson()
    expect(moveStep(l, l.steps[1].id, -1).steps.map((s) => s.type)).toEqual(['code', 'explain'])
    expect(moveStep(l, l.steps[1].id, 1)).toEqual(l)
    expect(moveStep(l, l.steps[0].id, -1)).toEqual(l)
  })
})
