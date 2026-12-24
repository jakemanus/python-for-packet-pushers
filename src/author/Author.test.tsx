import { act, render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import type { PythonRunner } from '../lesson/LessonPlayer'
import Author from './Author'
import type { Review } from './checker'
import type { LessonDraft } from './drafts'

const lesson: LessonDraft = {
  id: 'my-1', title: 'Port status',
  steps: [
    { id: 'my-1-a', type: 'explain', text: 'Ports have a state.' },
    { id: 'my-1-b', type: 'code', prompt: 'Set msg to up.', starter: '', solution: 'msg = "up"', variables: 'msg' },
  ],
}
const good: Review = {
  problems: [], python: 'LESSON = 1\n',
  lesson: { id: 'my-1', title: 'Port status', minutes: 1, steps: [{ id: 'my-1-a', type: 'explain', body: '<p>Ports have a state.</p>' }] },
}
const bad: Review = { problems: [{ step: 'my-1-b', message: 'Write the question.' }], lesson: null, python: '' }

function setup({ lessons = [lesson], review = good }: { lessons?: LessonDraft[]; review?: Review } = {}) {
  const save = vi.fn<(l: LessonDraft, at?: string) => Promise<void>>(async () => {})
  const remove = vi.fn<(id: string) => Promise<void>>(async () => {})
  const saveFile = vi.fn()
  const run = vi.fn<PythonRunner['run']>(async () => ({ ok: true, stdout: `\n${JSON.stringify(review)}\n`, error: null, checks: [] }))
  const view = render(<Author lessons={lessons} runner={{ run }} save={save} remove={remove} saveFile={saveFile} onBack={() => {}} />)
  return { save, remove, saveFile, run, view }
}
const click = (name: RegExp | string) => userEvent.click(screen.getByRole('button', { name }))

beforeEach(() => localStorage.clear())

describe('writing a lesson', () => {
  it('writes a new lesson and saves it on the way out', async () => {
    const { save } = setup({ lessons: [] })
    await click(/new lesson/i)
    await userEvent.type(screen.getByLabelText(/lesson title/i), 'VLANs')
    await click(/^step 1: explain/i)
    await userEvent.type(screen.getByLabelText(/^explanation/i), 'A VLAN has a number.')
    await click(/back to the lesson/i)
    expect(save).not.toHaveBeenCalled()
    await click(/back to my lessons/i)
    expect(save).toHaveBeenCalledTimes(1)
    expect(save.mock.calls[0][0]).toMatchObject({ title: 'VLANs', steps: [{ type: 'explain', text: 'A VLAN has a number.' }, { type: 'code' }] })
  })

  it('saves nothing when nothing changed', async () => {
    const { save } = setup()
    await click(/edit port status/i)
    await click(/back to my lessons/i)
    expect(save).not.toHaveBeenCalled()
  })

  it('stays in the editor when saving fails, so nothing is lost', async () => {
    const { save } = setup()
    save.mockRejectedValueOnce(new Error('disk full'))
    await click(/edit port status/i)
    await userEvent.type(screen.getByLabelText(/lesson title/i), '!')
    await click(/back to my lessons/i)
    expect(await screen.findByRole('alert')).toHaveTextContent(/disk full/)
    await click(/back to my lessons/i)
    expect(save).toHaveBeenCalledTimes(2)
  })

  it('saves when the app goes to the background', async () => {
    const { save } = setup()
    await click(/edit port status/i)
    await userEvent.type(screen.getByLabelText(/lesson title/i), '!')
    const hidden = vi.spyOn(document, 'visibilityState', 'get').mockReturnValue('hidden')
    await act(async () => void document.dispatchEvent(new Event('visibilitychange')))
    hidden.mockRestore()
    expect(save.mock.calls[0][0].title).toBe('Port status!')
  })

  it('brings back edits the app never got to save, dated when they were made', async () => {
    const first = setup()
    await click(/edit port status/i)
    await userEvent.type(screen.getByLabelText(/lesson title/i), '!')
    first.view.unmount() // closed without leaving the editor
    const { save } = setup()
    await vi.waitFor(() => expect(save).toHaveBeenCalledTimes(1))
    expect(save.mock.calls[0][0].title).toBe('Port status!')
    expect(save.mock.calls[0][1]).toMatch(/^\d{4}-.*Z$/)
  })

  it('adds, moves and deletes steps', async () => {
    const { save } = setup()
    await click(/edit port status/i)
    await userEvent.click(within(screen.getByRole('group', { name: /add a step/i })).getByRole('button', { name: /predict/i }))
    await click(/back to the lesson/i)
    expect(screen.getByRole('button', { name: /^step 2: predict/i })).toBeInTheDocument()
    await click(/move step 2 up/i)
    await click(/^step 2: explain/i)
    await click(/delete this step/i)
    await click(/back to my lessons/i)
    expect(save.mock.calls[0][0].steps.map((s) => s.type)).toEqual(['predict', 'code'])
  })

  it('adds and removes wrong answers', async () => {
    const { save } = setup()
    await click(/edit port status/i)
    await userEvent.click(within(screen.getByRole('group', { name: /add a step/i })).getByRole('button', { name: /predict/i }))
    await click(/add a wrong answer/i)
    await userEvent.type(screen.getByLabelText('Wrong answer 1'), 'down')
    await click(/add a wrong answer/i)
    await userEvent.type(screen.getByLabelText('Wrong answer 2'), 'up')
    await click(/remove wrong answer 1/i)
    expect(screen.getByLabelText('Wrong answer 1')).toHaveValue('up')
    await click(/back to the lesson/i)
    await click(/back to my lessons/i)
    expect(save.mock.calls[0][0].steps[1].wrong).toEqual(['up'])
  })

  it('deletes a lesson only after asking', async () => {
    const { remove } = setup()
    await click(/edit port status/i)
    await click(/delete this lesson/i)
    expect(remove).not.toHaveBeenCalled()
    await click(/delete for good/i)
    expect(remove).toHaveBeenCalledWith('my-1')
    expect(screen.getByRole('heading', { name: /my lessons/i })).toBeInTheDocument()
  })
})

describe('checking a lesson', () => {
  it('plays a lesson with nothing wrong, then comes back', async () => {
    setup()
    await click(/edit port status/i)
    await click(/check and play/i)
    expect(await screen.findByText('Ports have a state.')).toBeInTheDocument()
    await click(/continue/i)
    expect(await screen.findByRole('button', { name: /check and play/i })).toBeInTheDocument()
  })

  it('lists what to fix, and each one opens its step', async () => {
    setup({ review: bad })
    await click(/edit port status/i)
    await click(/check and play/i)
    expect(await screen.findByRole('region', { name: /1 thing to fix/i })).toHaveFocus()
    await userEvent.click(screen.getByRole('button', { name: /step 2.*write the question/i }))
    expect(screen.getByRole('heading', { name: /step 2: code/i })).toBeInTheDocument()
    expect(screen.getByRole('status')).toHaveTextContent('Write the question.')
  })

  it('hands over the Python file', async () => {
    const { saveFile } = setup()
    await click(/edit port status/i)
    await click(/get the python file/i)
    await vi.waitFor(() => expect(saveFile).toHaveBeenCalledWith('port_status.py', 'LESSON = 1\n'))
  })

  it('says so when Python cannot start', async () => {
    const { run } = setup()
    run.mockRejectedValueOnce(new Error('offline'))
    await click(/edit port status/i)
    await click(/check and play/i)
    expect(await screen.findByRole('alert')).toHaveTextContent(/offline/)
  })
})
