// Lessons the learner writes. A draft holds what was typed into the forms (fields.ts); the course's own
// Python rules turn it into a real lesson (content/pfpp/authoring.py), so nothing here judges content.
// Drafts are saved as events, so they're kept, synced and exported with everything else.
import type { ProgressEvent } from '../engine/engine'

export type StepType = 'explain' | 'predict' | 'tap_fill' | 'reorder' | 'spot_bug' | 'another_way' | 'code'
export type VariantDraft = { code: string; why: string }
export type FieldValue = string | string[] | VariantDraft[]
export type StepDraft = { id: string; type: StepType } & { [field: string]: FieldValue | undefined }
export type LessonDraft = { id: string; title: string; steps: StepDraft[] }

/** The lessons as they stand, last edited first. */
export function myLessons(events: ProgressEvent[]): LessonDraft[] {
  const latest = new Map<string, Extract<ProgressEvent, { type: 'lesson_saved' | 'lesson_deleted' }>>()
  for (const e of events) {
    if (e.type !== 'lesson_saved' && e.type !== 'lesson_deleted') continue
    const known = latest.get(e.lessonId)
    if (!known || e.at >= known.at) latest.set(e.lessonId, e)
  }
  return [...latest.values()]
    .sort((a, b) => b.at.localeCompare(a.at))
    .flatMap((e) => (e.type === 'lesson_saved' ? [e.lesson as LessonDraft] : []))
}

// Ids are permanent, like the course's. The prefix keeps them apart from the course's own.
const newId = (prefix: string) => `${prefix}-${Math.random().toString(36).slice(2, 10).padEnd(8, '0')}`

export const newStep = (lessonId: string, type: StepType): StepDraft => ({ id: newId(lessonId), type })

export function newLesson(): LessonDraft {
  const id = newId('my')
  return { id, title: '', steps: [newStep(id, 'explain'), newStep(id, 'code')] }
}

/** Lessons end with a code step, so anything else goes in front of a last code step. */
export function addStep(lesson: LessonDraft, step: StepDraft): LessonDraft {
  const at = step.type !== 'code' && lesson.steps.at(-1)?.type === 'code' ? lesson.steps.length - 1 : lesson.steps.length
  return { ...lesson, steps: lesson.steps.toSpliced(at, 0, step) }
}

export function moveStep(lesson: LessonDraft, stepId: string, by: -1 | 1): LessonDraft {
  const from = lesson.steps.findIndex((s) => s.id === stepId)
  const to = from + by
  if (from < 0 || to < 0 || to >= lesson.steps.length) return lesson
  return { ...lesson, steps: lesson.steps.toSpliced(from, 1).toSpliced(to, 0, lesson.steps[from]) }
}
