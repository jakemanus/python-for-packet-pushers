// The streak reminder on the profile: pick a time, turn it on or off.
import { useState } from 'react'
import type { ReminderState } from './reminders'
import './ReminderCard.css'

type Props = {
  state: ReminderState
  onTurnOn: (at: string) => Promise<ReminderState>
  onTurnOff: () => Promise<ReminderState>
}

const SUGGESTED = '19:00'
const HOURS = Array.from({ length: 18 }, (_, i) => i + 6) // 6 AM to 11 PM
const value = (hour: number) => `${String(hour).padStart(2, '0')}:00`
const label = (hour: number) => `${hour % 12 || 12} ${hour < 12 ? 'AM' : 'PM'}`

export function ReminderCard({ state, onTurnOn, onTurnOff }: Props) {
  const [picked, setPicked] = useState(SUGGESTED)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)
  if (state.status === 'unsupported') return null
  const on = state.status === 'on'

  const turnOn = async (at: string) => {
    setBusy(true)
    setError(null)
    try {
      const now = await onTurnOn(at)
      if (now.status === 'off') setError("Notifications weren't allowed, so the reminder is still off.")
    } catch (e) {
      setError(`The reminder didn't save. (${e instanceof Error ? e.message : String(e)})`)
    } finally {
      setBusy(false)
    }
  }
  const turnOff = async () => {
    setBusy(true)
    setError(null)
    try {
      await onTurnOff()
    } finally {
      setBusy(false)
    }
  }

  return (
    <section className="account" aria-labelledby="reminder-heading">
      <h2 id="reminder-heading">Streak reminder</h2>
      {state.status === 'blocked' ? (
        <p>Notifications are blocked for this app. Allow them in your browser's site settings, then open the app again.</p>
      ) : (
        <>
          <p>
            {on
              ? "You'll get a notification on this device on days you haven't reached your goal yet."
              : "Get a notification on this device when you haven't reached your goal yet."}
          </p>
          <div className="reminder__row">
            <label htmlFor="reminder-time">Remind me at</label>
            <select
              id="reminder-time"
              value={on ? state.at : picked}
              disabled={busy}
              onChange={(e) => (on ? void turnOn(e.target.value) : setPicked(e.target.value))}
            >
              {HOURS.map((h) => (
                <option key={h} value={value(h)}>
                  {label(h)}
                </option>
              ))}
            </select>
          </div>
          <button type="button" className="secondary" disabled={busy} onClick={() => void (on ? turnOff() : turnOn(picked))}>
            {on ? 'Turn off' : 'Turn on'}
          </button>
        </>
      )}
      {error && <p role="alert" className="account__error">{error}</p>}
    </section>
  )
}
