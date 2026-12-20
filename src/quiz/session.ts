// Turns a unit's test-out quiz into a playable lesson, and its finish into a unit_tested_out event on a pass.
import type { Lesson, Unit } from '../course/course'
import type { ProgressEvent, StepAnswered } from '../engine/engine'
import { type QuizResult, quizResult } from '../engine/quiz'

export const quizLessonId = (unitId: string) => `quiz-${unitId}`

export function quizLesson(unit: Unit): Lesson {
  const steps = unit.quiz ?? []
  return { id: quizLessonId(unit.id), title: `Test out of ${unit.title}`, minutes: steps.length, steps }
}

export function quizRecorder(unit: Unit, record: (e: ProgressEvent) => Promise<void> | void) {
  const questions = (unit.quiz ?? []).map((s) => s.id)
  const answers: StepAnswered[] = []
  const result = (): QuizResult => quizResult(questions, answers)
  return {
    record: (e: ProgressEvent) => {
      if (e.type === 'step_answered') answers.push(e)
      // finishing a quiz is not a lesson: a pass tests out of the unit, a fail just ends
      if (e.type !== 'lesson_completed') return record(e)
      if (result().passed) return record({ id: e.id, at: e.at, type: 'unit_tested_out', unitId: unit.id })
    },
    result,
  }
}
