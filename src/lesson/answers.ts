import type { PredictStep, TapFillStep } from '../course/course'

/** Split code on {0}, {1}… placeholders into text pieces and blank indexes. */
export function pieces(code: string): (string | number)[] {
  return code.split(/\{(\d+)\}/).map((p, i) => (i % 2 ? Number(p) : p))
}
export const predictAnswer = (s: PredictStep) => s.options[s.answer]
export const tapFillAnswer = (s: TapFillStep) => pieces(s.code).map((p) => (typeof p === 'number' ? s.answer[p] : p)).join('')
