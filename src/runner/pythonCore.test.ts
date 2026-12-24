// @vitest-environment node
// Integration test against real Pyodide (real CPython compiled to WebAssembly).
import { loadPyodide } from 'pyodide'
import { beforeAll, describe, expect, it } from 'vitest'
import harness from '../../content/pfpp/harness.py?raw'
import { type PythonCore, createPythonCore } from './pythonCore'
import courseJson from '../../public/course.json'
import { type CodeStep, parseCourse } from '../course/course'

const course = parseCourse(courseJson)

let core: PythonCore

beforeAll(async () => {
  core = await createPythonCore(() => loadPyodide(), harness)
}, 60_000)

describe('real Python via Pyodide', () => {
  it('passes code that meets its checks and captures print output', async () => {
    const r = await core.run('msg = f"{1 + 1} links"\nprint(msg)', 'check("msg", msg, "2 links")')
    expect(r.ok).toBe(true)
    expect(r.stdout).toBe('2 links\n')
    expect(r.checks).toEqual([{ name: 'msg', passed: true, got: "'2 links'", expected: "'2 links'" }])
  })

  it('reports a failing check with what the code produced and what was expected', async () => {
    const r = await core.run('vlan = 10', 'check("vlan is text", vlan, "10")')
    expect(r.ok).toBe(false)
    expect(r.checks[0]).toEqual({ name: 'vlan is text', passed: false, got: '10', expected: "'10'" })
  })

  it('reports an exception with its type and line', async () => {
    const r = await core.run('x = 1\ny = parts[3]', '')
    expect(r.ok).toBe(false)
    expect(r.error).toMatchObject({ type: 'NameError', line: 2 })
  })

  it('runs setup first, and each run starts clean', async () => {
    expect((await core.run('n = len(text.split())', 'check("n", n, 2)', 'text = "Et1 up"')).ok).toBe(true)
    const r = await core.run('print(n)', '')
    expect(r.error?.type).toBe('NameError')
  })

  it('gives lab code its files in the working directory, fresh on every run', async () => {
    const files = { 'status.txt': 'Et1 up\nEt2 down\n' }
    const r = await core.run('lines = open("status.txt").read().splitlines()', 'check("lines", lines, ["Et1 up", "Et2 down"])', '', files)
    expect(r.ok).toBe(true)
    await core.run('open("status.txt", "w").write("changed")', '', '', files)
    expect((await core.run('text = open("status.txt").read()', 'check("text", text, "Et1 up\\nEt2 down\\n")', '', files)).ok).toBe(true)
    expect((await core.run('open("status.txt")', '')).error?.type).toBe('FileNotFoundError')
  })

  it('every rewrite card starts from a working answer in the old style, and its answer passes', async () => {
    const rewrites = course.rewrites ?? []
    expect(rewrites.length).toBeGreaterThan(0)
    for (const r of rewrites) {
      expect((await core.run(r.solution, r.checks, r.setup)).ok, r.id).toBe(true)
      const before = await core.run(r.starter, r.checks, r.setup)
      expect(before.error, r.id).toBeNull()
      expect(before.checks.filter((c) => !c.passed).every((c) => /^(Uses|Doesn't use) /.test(c.name)), r.id).toBe(true)
      expect(before.ok, r.id).toBe(false)
    }
  })

  it('every boss lab answer passes its checks in the browser\'s Python, and no starter does', async () => {
    const labs = course.units.flatMap((u) => u.labs)
    expect(labs.length).toBeGreaterThanOrEqual(8)
    for (const lab of labs) {
      const { files } = lab
      expect((await core.run(lab.solution, lab.checks, '', files)).ok, lab.id).toBe(true)
      expect((await core.run(lab.starter, lab.checks, '', files)).ok, lab.id).toBe(false)
    }
  })

  it("every lesson and quiz answer passes its checks in the browser's Python", async () => {
    const steps = course.units.flatMap((u) => [...u.lessons.flatMap((l) => l.steps), ...(u.quiz ?? [])])
    for (const s of steps.filter((s): s is CodeStep => s.type === 'code')) {
      const r = await core.run(s.solution, s.checks, s.setup)
      expect(r, s.id).toMatchObject({ ok: true })
    }
  }, 60_000)
})
