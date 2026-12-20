import { render, screen, within } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import App from './App'
import type { Course } from './course/course'

const course: Course = {
  version: 1,
  harness: '',
  units: [
    {
      id: 'access', title: 'Access', host: 'acc-01', labs: [],
      lessons: [
        { id: 'acc-l01', title: 'Print and variables', minutes: 5, steps: [] },
        { id: 'acc-l02', title: 'Clean up a line of text', minutes: 6, steps: [] },
      ],
    },
    { id: 'distribution', title: 'Distribution', host: 'dist-01', labs: [], lessons: [] },
  ],
}

describe('App', () => {
  it('shows the app name', async () => {
    render(<App load={async () => course} />)
    expect(screen.getByRole('heading', { name: /python for packet pushers/i })).toBeInTheDocument()
  })

  it('draws every unit from the course as a device on the skill map', async () => {
    render(<App load={async () => course} />)
    const map = await screen.findByRole('list', { name: /skill map/i })
    expect(within(map).getByRole('button', { name: /access/i })).toBeInTheDocument()
    expect(within(map).getByRole('button', { name: /distribution/i })).toBeInTheDocument()
  })

  it('lists the lessons of the first unit and offers to start the first one', async () => {
    render(<App load={async () => course} />)
    expect(await screen.findByText('Print and variables')).toBeInTheDocument()
    expect(screen.getByText('Clean up a line of text')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /start: print and variables/i })).toBeInTheDocument()
  })

  it('says what went wrong when the course cannot load', async () => {
    render(<App load={async () => { throw new Error('course.json: 404') }} />)
    expect(await screen.findByRole('alert')).toHaveTextContent(/couldn't load the lessons/i)
  })
})
