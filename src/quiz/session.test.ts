import { describe, expect, it } from 'vitest'
import type { Unit } from '../course/course'
import type { ProgressEvent } from '../engine/engine'
import { quizLesson, quizRecorder } from './session'

const q = (id: string) => ({ id, type: 'predict' as const, prompt: '?', code: 'print(1)', options: ['1', '2'], answer: 0 })
const unit: Unit = { id: 'access', title: 'Access', host: 'acc-01', lessons: [], labs: [], quiz: ['a', 'b', 'c', 'd', 'e'].map(q) }

let n = 0
const at = '2026-12-20T15:00:00Z'
const answered = (stepId: string, correct: boolean): ProgressEvent => ({
  id: `x${n++}`, at, type: 'step_answered', lessonId: 'quiz-access', stepId, kind: 'tap', correct, firstTry: true,
})
const finished = (): ProgressEvent => ({ id: `x${n++}`, at, type: 'lesson_completed', lessonId: 'quiz-access' })

describe('quizLesson', () => {
  it('turns a unit quiz into a playable lesson', () => {
    const lesson = quizLesson(unit)
    expect(lesson.id).toBe('quiz-access')
    expect(lesson.title).toBe('Test out of Access')
    expect(lesson.steps.map((s) => s.id)).toEqual(['a', 'b', 'c', 'd', 'e'])
  })
})

describe('quizRecorder', () => {
  it('records the answers, and a pass as testing out of the unit', async () => {
    const saved: ProgressEvent[] = []
    const quiz = quizRecorder(unit, (e) => void saved.push(e))
    for (const id of ['a', 'b', 'c', 'd']) await quiz.record(answered(id, true))
    await quiz.record(answered('e', false))
    await quiz.record(finished())
    expect(saved.map((e) => e.type)).toEqual([...Array(5).fill('step_answered'), 'unit_tested_out'])
    expect(saved.at(-1)).toMatchObject({ type: 'unit_tested_out', unitId: 'access' })
    expect(quiz.result()).toEqual({ right: 4, total: 5, passed: true })
  })

  it('a fail keeps the answers but skips nothing, and never counts as a lesson', async () => {
    const saved: ProgressEvent[] = []
    const quiz = quizRecorder(unit, (e) => void saved.push(e))
    await quiz.record(answered('a', false))
    await quiz.record(finished())
    expect(saved.map((e) => e.type)).toEqual(['step_answered'])
    expect(quiz.result()).toEqual({ right: 0, total: 5, passed: false })
  })
})
