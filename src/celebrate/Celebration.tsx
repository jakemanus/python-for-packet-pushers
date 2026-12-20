// Full-screen moments: lesson complete, daily goal hit, promotion. One at a time, tap to move on.
import { useEffect, useRef } from 'react'
import './Celebration.css'

export type Moment =
  | { kind: 'lesson'; title: string; xp: number }
  | { kind: 'review'; xp: number }
  | { kind: 'goal'; goal: number; streak: number }
  | { kind: 'rank'; name: string }

const heading = (m: Moment) =>
  m.kind === 'lesson' ? 'Lesson complete' : m.kind === 'review' ? 'Review done' : m.kind === 'goal' ? 'Daily goal hit' : `Promoted to ${m.name}`

export function Celebration({ moment, onContinue }: { moment: Moment; onContinue: () => void }) {
  const button = useRef<HTMLButtonElement>(null)
  useEffect(() => button.current?.focus(), [moment])
  return (
    <div className={`celebrate celebrate--${moment.kind}`} role="dialog" aria-modal="true" aria-label={heading(moment)}>
      <div className="celebrate__body">
        <div className="celebrate__link" aria-hidden="true">
          <span className="celebrate__port" />
          <span className="celebrate__cable" />
          <span className="celebrate__port" />
        </div>
        <p className="celebrate__status" aria-hidden="true">
          {moment.kind === 'rank' ? 'line protocol is up' : moment.kind === 'goal' ? 'goal reached' : 'link up'}
        </p>
        <h1>{heading(moment)}</h1>
        {moment.kind === 'lesson' && (
          <p className="celebrate__detail">
            {moment.title}
            <strong>+{moment.xp} XP</strong>
          </p>
        )}
        {moment.kind === 'review' && (
          <p className="celebrate__detail">
            Cards you got right come back later; the rest come back tomorrow.
            <strong>+{moment.xp} XP</strong>
          </p>
        )}
        {moment.kind === 'goal' && (
          <p className="celebrate__detail">
            {moment.goal} XP today. Streak: {moment.streak} day{moment.streak === 1 ? '' : 's'}. Keep going if you like: there's no cap.
          </p>
        )}
        {moment.kind === 'rank' && <p className="celebrate__detail">A new rank on your profile. Next stop: the next device up the map.</p>}
      </div>
      <footer className="dock">
        <button ref={button} type="button" className="primary" onClick={onContinue}>
          Continue
        </button>
      </footer>
    </div>
  )
}
