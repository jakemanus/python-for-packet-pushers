// The editor's behaviour, kept free of the DOM so it can be tested on a bare EditorState.
import { closeBrackets, closeBracketsKeymap, insertBracket } from '@codemirror/autocomplete'
import { defaultKeymap, history, historyKeymap, indentLess, indentMore, undo } from '@codemirror/commands'
import { python } from '@codemirror/lang-python'
import { indentOnInput, indentUnit } from '@codemirror/language'
import type { EditorState, Extension, Transaction } from '@codemirror/state'
import { keymap } from '@codemirror/view'

/** The key bar above the phone keyboard, in order (spec #12; \ and + are for regex, #23). */
export const KEYS = ['Tab', ':', '(', ')', '[', ']', '{', '}', '"', '.', '_', '=', '\\', '+', '#', 'Undo'] as const

const INDENT = '    '

/** Everything except the view: Python, 4-space indents, auto-indent after a colon, auto-close brackets, undo. */
export function editorExtensions(): Extension[] {
  return [
    python(),
    indentUnit.of(INDENT),
    indentOnInput(),
    history(),
    closeBrackets(),
    keymap.of([...closeBracketsKeymap, ...defaultKeymap, ...historyKeymap, { key: 'Tab', run: insertIndent, shift: indentLess }]),
  ]
}

type Target = { state: EditorState; dispatch: (tr: Transaction) => void }

function insertIndent({ state, dispatch }: Target): boolean {
  if (!state.selection.ranges.every((r) => r.empty)) return indentMore({ state, dispatch })
  dispatch(state.update(state.replaceSelection(INDENT), { scrollIntoView: true, userEvent: 'input' }))
  return true
}

/** Do what a key-bar key does, at the cursor. */
export function runKey(key: string, target: Target): boolean {
  if (key === 'Undo') return undo(target)
  if (key === 'Tab') return insertIndent(target)
  const { state, dispatch } = target
  const bracket = insertBracket(state, key) // opens a pair, or steps over an auto-inserted closer
  dispatch(bracket ?? state.update(state.replaceSelection(key), { scrollIntoView: true, userEvent: 'input.type' }))
  return true
}
