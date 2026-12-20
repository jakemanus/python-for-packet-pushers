import { describe, expect, it, vi } from 'vitest'
import { fetchCourse, parseCourse } from './course'

const minimal = {
  version: 1,
  harness: 'def run(): pass',
  units: [
    {
      id: 'access',
      title: 'Access',
      host: 'acc-01',
      labs: [],
      lessons: [{ id: 'acc-l01', title: 'Print and variables', minutes: 5, steps: [{ id: 's1', type: 'explain', body: '<p>Hi</p>' }] }],
    },
  ],
}

describe('parseCourse', () => {
  it('accepts a well-formed course', () => {
    const course = parseCourse(minimal)
    expect(course.units[0].lessons[0].id).toBe('acc-l01')
  })

  it('rejects data that is not a course', () => {
    expect(() => parseCourse({ version: 1 })).toThrow(/units/)
    expect(() => parseCourse({ ...minimal, units: [{ id: 'x' }] })).toThrow(/lessons/)
  })
})

describe('fetchCourse', () => {
  it('loads course.json relative to the app base path', async () => {
    const fetcher = vi.fn().mockResolvedValue(new Response(JSON.stringify(minimal)))
    const course = await fetchCourse('/python-for-packet-pushers/', fetcher)
    expect(fetcher).toHaveBeenCalledWith('/python-for-packet-pushers/course.json')
    expect(course.version).toBe(1)
  })

  it('explains a failed download', async () => {
    const fetcher = vi.fn().mockResolvedValue(new Response('nope', { status: 404 }))
    await expect(fetchCourse('/', fetcher)).rejects.toThrow(/404/)
  })
})
