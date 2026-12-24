import { describe, expect, it } from 'vitest'
import type { Course } from '../course/course'
import type { ProgressEvent } from '../engine/engine'
import { reviewLesson, reviewRecorder } from './session'

const code = (id: string) => ({ id, type: 'code' as const, prompt: id, starter: '', solution: '', checks: '', hints: [], alternatives: [] })
const course: Course = {
  version: 1, harness: '',
  units: [{ id: 'access', title: 'A', host: 'a', labs: [], lessons: [{ id: 'l', title: 'L', minutes: 1, steps: [code('c1')] }] }],
  drills: [{ id: 'recall-01', title: 'R', levels: [1, 2, 3, 4, 5].map((n) => code(`recall-01-l${n}`)) }],
}

describe('review session', () => {
  it('plays step cards as their step and drill cards at their level; missing steps drop out', () => {
    const { lesson } = reviewLesson(course, [
      { id: 'c1', kind: 'step' }, { id: 'gone', kind: 'step' }, { id: 'recall-01', kind: 'drill', level: 3 },
    ])
    expect(lesson.steps.map((s) => s.id)).toEqual(['c1', 'recall-01-l3'])
  })

  it('test-out quiz questions come back in review like lesson steps', () => {
    const withQuiz: Course = { ...course, units: [{ ...course.units[0], quiz: [code('acc-quiz-code')] }] }
    expect(reviewLesson(withQuiz, [{ id: 'acc-quiz-code', kind: 'step' }]).lesson.steps.map((s) => s.id)).toEqual(['acc-quiz-code'])
  })

  it('plays a rewrite card as its rewrite and records the answer against the original step', () => {
    const withRewrite: Course = { ...course, rewrites: [{ ...code('rw-c1'), of: 'c1', when_to_use: 'Either.' }] }
    const { lesson, cardOf } = reviewLesson(withRewrite, [{ id: 'c1', kind: 'rewrite', rewriteId: 'rw-c1' }])
    expect(lesson.steps.map((s) => s.id)).toEqual(['rw-c1'])
    const out: ProgressEvent[] = []
    reviewRecorder(cardOf, (e) => { out.push(e) })({
      id: '1', at: '2026-12-20T18:00:00Z', type: 'step_answered', lessonId: 'review', stepId: 'rw-c1', kind: 'code', correct: true, firstTry: true,
    })
    expect(out).toEqual([{ id: '1', at: '2026-12-20T18:00:00Z', type: 'review_answered', cardId: 'c1', correct: true }])
  })

  it('records only the first answer per card, a shown answer counts as wrong, and the end as a session', () => {
    const { cardOf } = reviewLesson(course, [{ id: 'recall-01', kind: 'drill', level: 3 }])
    const out: ProgressEvent[] = []
    const rec = reviewRecorder(cardOf, (e) => { out.push(e) })
    const at = '2026-12-20T18:00:00Z'
    const base = { at, type: 'step_answered' as const, lessonId: 'review', stepId: 'recall-01-l3', kind: 'code' as const, firstTry: true }
    rec({ ...base, id: '1', correct: false })
    rec({ ...base, id: '2', correct: true })
    rec({ id: '3', at, type: 'lesson_completed', lessonId: 'review' })
    expect(out).toEqual([
      { id: '1', at, type: 'review_answered', cardId: 'recall-01', correct: false },
      { id: '3', at, type: 'review_session_completed' },
    ])
    const out2: ProgressEvent[] = []
    reviewRecorder(cardOf, (e) => { out2.push(e) })({ ...base, id: '4', correct: true, help: 'answer' })
    expect(out2[0]).toMatchObject({ correct: false })
  })
})
