// CodeMirror 6 editor for phones: Python highlighting, a key bar for the symbols that are
// buried on a phone keyboard, and Ctrl/Cmd+Enter to check on a PC.
import { HighlightStyle, syntaxHighlighting } from '@codemirror/language'
import { EditorState } from '@codemirror/state'
import { EditorView, keymap } from '@codemirror/view'
import { tags as t } from '@lezer/highlight'
import { useEffect, useRef } from 'react'
import './CodeEditor.css'
import { KEYS, editorExtensions, runKey } from './keys'

type Props = { initial: string; onChange: (code: string) => void; onRun: () => void; label: string }

const highlight = HighlightStyle.define([
  { tag: [t.keyword, t.controlKeyword, t.definitionKeyword, t.operatorKeyword], color: '#7cc4ff' },
  { tag: [t.string, t.special(t.string)], color: '#5be49b' },
  { tag: [t.number, t.bool, t.null], color: '#ffb84d' },
  { tag: t.comment, color: '#9db0c8', fontStyle: 'italic' },
  { tag: [t.function(t.variableName), t.function(t.propertyName)], color: '#e8eef6', fontWeight: '600' },
])

export function CodeEditor({ initial, onChange, onRun, label }: Props) {
  const host = useRef<HTMLDivElement>(null)
  const view = useRef<EditorView | null>(null)
  const latest = useRef({ onChange, onRun })
  useEffect(() => {
    latest.current = { onChange, onRun }
  })

  useEffect(() => {
    const v = new EditorView({
      parent: host.current!,
      state: EditorState.create({
        doc: initial,
        extensions: [
          keymap.of([{ key: 'Mod-Enter', run: () => (latest.current.onRun(), true) }]),
          ...editorExtensions(),
          syntaxHighlighting(highlight),
          EditorView.lineWrapping,
          EditorView.contentAttributes.of({
            'aria-label': label, autocorrect: 'off', autocapitalize: 'off', spellcheck: 'false', autocomplete: 'off',
          }),
          EditorView.updateListener.of((u) => u.docChanged && latest.current.onChange(u.state.doc.toString())),
        ],
      }),
    })
    view.current = v
    return () => v.destroy()
    // The editor owns its text after mount; a new step remounts it (keyed by the player).
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const press = (key: string) => {
    const v = view.current
    if (!v) return
    runKey(key, v)
    v.focus()
  }

  return (
    <div className="code-editor">
      <div ref={host} className="code-editor__host" />
      <div className="keybar" role="toolbar" aria-label="Symbols">
        {KEYS.map((k) => (
          <button
            key={k}
            type="button"
            className="keybar__key"
            aria-label={k === 'Tab' ? 'Indent' : k === 'Undo' ? 'Undo' : `Insert ${k}`}
            // keep focus (and the phone keyboard) in the editor
            onMouseDown={(e) => e.preventDefault()}
            onClick={() => press(k)}
          >
            {k === 'Tab' ? '⇥' : k === 'Undo' ? '↶' : k}
          </button>
        ))}
      </div>
    </div>
  )
}
