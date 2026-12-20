// jsdom can't drive CodeMirror's contenteditable, so component tests swap in a textarea with the
// same props. The real editor is covered by keys.test.ts and the Playwright tests.
import { useState } from 'react'

type Props = { initial: string; onChange: (code: string) => void; onRun: () => void; label: string }

export function CodeEditor({ initial, onChange, label }: Props) {
  const [value, setValue] = useState(initial)
  return (
    <textarea
      aria-label={label}
      value={value}
      onChange={(e) => {
        setValue(e.target.value)
        onChange(e.target.value)
      }}
    />
  )
}
