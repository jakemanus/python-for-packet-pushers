// The form for one step. Every change goes straight to the lesson; there is nothing to submit.
import { useEffect, useId, useRef } from 'react'
import { CodeEditor } from '../editor/CodeEditor'
import type { FieldValue, StepDraft, VariantDraft } from './drafts'
import { type Field, STEP_TYPES } from './fields'

type Props = {
  step: StepDraft
  number: number
  problems: string[]
  onChange: (key: string, value: FieldValue) => void
  onDelete: () => void
  onBack: () => void
}

const capital = (s: string) => s.replace(/^./, (c) => c.toUpperCase())

export function StepForm({ step, number, problems, onChange, onDelete, onBack }: Props) {
  const type = STEP_TYPES[step.type]
  const heading = useRef<HTMLHeadingElement>(null)
  useEffect(() => heading.current?.focus(), []) // starts at the top, for eyes and screen readers alike
  return (
    <main className="shell author">
      <header className="author__top">
        <button type="button" className="secondary" onClick={onBack}>← Back to the lesson</button>
      </header>
      <h1 ref={heading} tabIndex={-1}>Step {number}: {type.name}</h1>
      {problems.length > 0 && (
        <div role="status" className="author__problem">
          {problems.map((p) => <pre key={p}>{p}</pre>)}
        </div>
      )}
      {type.fields.map((f) => (
        <FormField key={f.key} field={f} value={step[f.key]} onChange={(v) => onChange(f.key, v)} />
      ))}
      <button type="button" className="secondary author__delete" onClick={onDelete}>Delete this step</button>
    </main>
  )
}

function FormField({ field, value, onChange }: { field: Field; value: FieldValue | undefined; onChange: (v: FieldValue) => void }) {
  const id = useId()
  const help = field.help && <p id={`${id}-help`} className="author__help">{field.help}</p>
  if (field.item) return <Repeating field={field} item={field.item} help={help} value={(value ?? []) as string[] | VariantDraft[]} onChange={onChange} />
  const text = (value ?? '') as string
  if (field.kind === 'code')
    return (
      <div className="author__field">
        <p className="author__label">{field.label}</p>
        {help}
        <CodeEditor initial={text} onChange={onChange} onRun={() => {}} label={field.label} />
      </div>
    )
  const common = { id, value: text, 'aria-describedby': field.help ? `${id}-help` : undefined }
  return (
    <div className="author__field">
      <label htmlFor={id} className="author__label">{field.label}</label>
      {help}
      {field.kind === 'line' ? (
        <input {...common} autoCapitalize="off" autoCorrect="off" spellCheck={false} onChange={(e) => onChange(e.target.value)} />
      ) : (
        <textarea {...common} rows={4} onChange={(e) => onChange(e.target.value)} />
      )}
    </div>
  )
}

type RepeatingProps = { field: Field; item: string; help: React.ReactNode; value: string[] | VariantDraft[]; onChange: (v: FieldValue) => void }

function Repeating({ field, item, help, value, onChange }: RepeatingProps) {
  const entries: (string | VariantDraft)[] = value
  const set = (next: (string | VariantDraft)[]) => onChange(next as FieldValue)
  const name = (i: number) => `${capital(item)} ${i + 1}`
  return (
    <div className="author__field" role="group" aria-label={field.label}>
      <p className="author__label">{field.label}</p>
      {help}
      {entries.map((entry, i) => {
        const change = (v: string | VariantDraft) => set(entries.with(i, v))
        return (
          // the code editor owns its text, so a changed count has to rebuild the list
          <div key={`${i} of ${entries.length}`} className="author__entry">
            {typeof entry !== 'string' ? (
              <>
                <CodeEditor initial={entry.code} onChange={(code) => change({ ...entry, code })} onRun={() => {}} label={name(i)} />
                <label className="author__why">
                  Why it is the same or different
                  <textarea rows={2} value={entry.why} onChange={(e) => change({ ...entry, why: e.target.value })} />
                </label>
              </>
            ) : field.kind === 'codes' ? (
              <CodeEditor initial={entry} onChange={change} onRun={() => {}} label={name(i)} />
            ) : (
              <textarea rows={1} aria-label={name(i)} value={entry} onChange={(e) => change(e.target.value)} />
            )}
            <button type="button" className="secondary" aria-label={`Remove ${item} ${i + 1}`} onClick={() => set(entries.toSpliced(i, 1))}>
              Remove
            </button>
          </div>
        )
      })}
      <button type="button" className="secondary" onClick={() => set([...entries, field.kind === 'variants' ? { code: '', why: '' } : ''])}>
        + Add a {item}
      </button>
    </div>
  )
}
