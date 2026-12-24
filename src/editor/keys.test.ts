// @vitest-environment node
import { EditorSelection, EditorState, type Transaction } from '@codemirror/state'
import { describe, expect, it } from 'vitest'
import { KEYS, editorExtensions, runKey } from './keys'

function at(doc: string, cursor = doc.length) {
  let state = EditorState.create({ doc, selection: EditorSelection.cursor(cursor), extensions: editorExtensions() })
  const press = (key: string) => {
    runKey(key, { state, dispatch: (tr: Transaction) => (state = tr.state) })
    return { text: state.doc.toString(), cursor: state.selection.main.head }
  }
  return press
}

describe('key bar', () => {
  it('has the keys the spec asks for', () => {
    expect(KEYS).toEqual(['Tab', ':', '(', ')', '[', ']', '{', '}', '"', '.', '_', '=', '\\', '+', '#', 'Undo'])
  })

  it('inserts plain characters at the cursor', () => {
    expect(at('ab', 1)(':')).toEqual({ text: 'a:b', cursor: 2 })
    expect(at('x')('=')).toEqual({ text: 'x=', cursor: 2 })
  })

  it('opening brackets and quotes close themselves, cursor in between', () => {
    expect(at('print')('(')).toEqual({ text: 'print()', cursor: 6 })
    expect(at('x = ')('"')).toEqual({ text: 'x = ""', cursor: 5 })
    expect(at('d = ')('{')).toEqual({ text: 'd = {}', cursor: 5 })
  })

  it('a closing bracket steps over the one that was auto-inserted', () => {
    const press = at('print')
    press('(')
    expect(press(')')).toEqual({ text: 'print()', cursor: 7 })
  })

  it('Tab indents with four spaces', () => {
    expect(at('')('Tab')).toEqual({ text: '    ', cursor: 4 })
  })

  it('Undo takes back the last key', () => {
    const press = at('x')
    press('=')
    expect(press('Undo').text).toBe('x')
  })
})
