import { describe, expect, it } from 'vitest'
import { type ProgressEvent, type StepAnswered, progress } from './engine'
import type { CourseOutline } from './engine'
import { quizResult } from './quiz'

const course: CourseOutline = {
  units: [
    { id: 'access', lessons: [{ id: 'acc-l01' }, { id: 'acc-l02' }] },
    { id: 'distribution', lessons: [{ id: 'dist-l01' }] },
  ],
}

let n = 0
const at = '2026-12-20T15:00:00Z'
const answer = (stepId: string, correct: boolean, extra: Partial<StepAnswered> = {}): StepAnswered => ({
  id: `q${n++}`, type: 'step_answered', at, lessonId: 'quiz-access', stepId, kind: 'tap', correct, firstTry: true, ...extra,
})
const testedOut = (unitId: string): ProgressEvent => ({ id: `q${n++}`, type: 'unit_tested_out', at, unitId })

describe('quizResult', () => {
  const questions = ['a', 'b', 'c', 'd', 'e']

  it('passes at 80% right', () => {
    const r = quizResult(questions, [answer('a', true), answer('b', true), answer('c', true), answer('d', true), answer('e', false)])
    expect(r).toEqual({ right: 4, total: 5, passed: true })
  })

  it('fails below 80%', () => {
    const r = quizResult(questions, [answer('a', true), answer('b', true), answer('c', true), answer('d', false), answer('e', false)])
    expect(r).toEqual({ right: 3, total: 5, passed: false })
  })

  it('counts only the first answer to each question', () => {
    const r = quizResult(['a', 'b'], [answer('a', false), answer('a', true), answer('b', true)])
    expect(r.right).toBe(1)
  })

  it('a hint or a shown answer does not count as right', () => {
    const r = quizResult(['a', 'b'], [answer('a', true, { help: 'hint' }), answer('b', true, { help: 'answer' })])
    expect(r.right).toBe(0)
  })

  it('a question left unanswered counts as wrong', () => {
    expect(quizResult(['a', 'b'], [answer('a', true)])).toEqual({ right: 1, total: 2, passed: false })
  })
})

describe('progress: testing out of a unit', () => {
  it('marks every lesson in the unit complete and opens the next unit', () => {
    const p = progress(course, [testedOut('access')])
    expect([...p.completedLessons].sort()).toEqual(['acc-l01', 'acc-l02'])
    expect(p.units).toEqual({ access: 'done', distribution: 'current' })
    expect(p.nextLesson).toEqual({ unitId: 'distribution', lessonId: 'dist-l01' })
  })

  it('earns no lesson bonuses for the skipped lessons', () => {
    expect(progress(course, [testedOut('access')]).xp).toBe(0)
  })

  it('ignores a unit that is not in the course', () => {
    expect(progress(course, [testedOut('nope')]).completedLessons.size).toBe(0)
  })
})
