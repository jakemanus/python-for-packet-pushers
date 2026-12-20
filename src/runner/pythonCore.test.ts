// @vitest-environment node
// Integration test against real Pyodide (real CPython compiled to WebAssembly).
import { loadPyodide } from 'pyodide'
import { beforeAll, describe, expect, it } from 'vitest'
import harness from '../../content/pfpp/harness.py?raw'
import { type PythonCore, createPythonCore } from './pythonCore'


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
})
