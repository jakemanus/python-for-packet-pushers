import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import type { Lesson, Step } from '../course/course'
import type { ProgressEvent } from '../engine/engine'
import { LessonPlayer } from './LessonPlayer'

const predict = (id: string): Step => ({ id, type: 'predict', prompt: `Question ${id}`, code: 'print(1)', options: ['1', '2'], answer: 0 })

describe('LessonPlayer in quiz mode', () => {
  it('a wrong answer shows the right one but does not come back, and the end says Finish quiz', async () => {
    const lesson: Lesson = { id: 'quiz-access', title: 'Test out of Access', minutes: 2, steps: [predict('a'), predict('b')] }
    const events: ProgressEvent[] = []
    render(<LessonPlayer lesson={lesson} quiz runner={{ run: async () => ({ ok: true, stdout: '', error: null, checks: [] }) }}
      record={(e) => { events.push(e) }} onDone={() => {}} onExit={() => {}} />)
    await userEvent.click(screen.getByRole('button', { name: '2' }))
    await userEvent.click(screen.getByRole('button', { name: /^check$/i }))
    const status = screen.getByRole('status')
    expect(status).toHaveTextContent(/not quite/i)
    expect(status).not.toHaveTextContent(/see this one again/i)
    await userEvent.click(screen.getByRole('button', { name: /continue/i }))
    expect(screen.getByText('Question b')).toBeInTheDocument()
    expect(screen.getByRole('progressbar', { name: /step 2 of 2/i })).toBeInTheDocument()
    await userEvent.click(screen.getByRole('button', { name: '1' }))
    await userEvent.click(screen.getByRole('button', { name: /^check$/i }))
    await userEvent.click(screen.getByRole('button', { name: /finish quiz/i }))
    expect(events.map((e) => e.type)).toEqual(['step_answered', 'step_answered', 'lesson_completed'])
  })
})
