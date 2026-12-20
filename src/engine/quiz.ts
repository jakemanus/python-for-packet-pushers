// Test-out quizzes (spec 20d): pass one and the unit's lessons count as done.
import { QUIZ } from './config'
import type { StepAnswered } from './engine'

export type QuizResult = { right: number; total: number; passed: boolean }

/** Score a quiz from its question ids and the answers given. Only a first answer, with no help, counts. */
export function quizResult(questions: string[], answers: StepAnswered[]): QuizResult {
  const first = new Map<string, StepAnswered>()
  for (const a of answers) if (!first.has(a.stepId)) first.set(a.stepId, a)
  const right = questions.filter((q) => {
    const a = first.get(q)
    return a?.correct && !a.help
  }).length
  const total = questions.length
  return { right, total, passed: total > 0 && right / total >= QUIZ.passShare }
}
