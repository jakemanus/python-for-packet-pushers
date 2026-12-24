// Full-screen moments: lesson complete, daily goal hit, promotion. One at a time, tap to move on.
import { useEffect, useRef } from 'react'
import './Celebration.css'

export type Moment =
  | { kind: 'lesson'; title: string; xp: number }
  | { kind: 'review'; xp: number }
  | { kind: 'lab'; title: string; xp: number }
  | { kind: 'incident'; title: string; xp: number }
  | { kind: 'goal'; per: 'day' | 'week'; goal: number; streak: number }
  | { kind: 'rank'; name: string; next: string | null }
  | { kind: 'quiz'; unit: string; right: number; total: number; passed: boolean; xp: number }

function heading(m: Moment): string {
  if (m.kind === 'lesson') return 'Lesson complete'
  if (m.kind === 'review') return 'Review done'
  if (m.kind === 'lab') return 'Lab cleared'
  if (m.kind === 'incident') return 'Ticket closed'
  if (m.kind === 'goal') return m.per === 'week' ? 'Weekly goal hit' : 'Daily goal hit'
  if (m.kind === 'quiz') return m.passed ? `Tested out of ${m.unit}` : 'Not this time'
  return `Promoted to ${m.name}`
}

function status(m: Moment): string {
  if (m.kind === 'rank') return 'line protocol is up'
  if (m.kind === 'goal') return 'goal reached'
  if (m.kind === 'quiz' && !m.passed) return 'link still down'
  return 'link up'
}

export function Celebration({ moment, onContinue }: { moment: Moment; onContinue: () => void }) {
  const button = useRef<HTMLButtonElement>(null)
  useEffect(() => button.current?.focus(), [moment])
  return (
    <div className={`celebrate celebrate--${moment.kind}${moment.kind === 'quiz' && !moment.passed ? ' celebrate--down' : ''}`} role="dialog" aria-modal="true" aria-label={heading(moment)}>
      <div className="celebrate__body">
        <div className="celebrate__link" aria-hidden="true">
          <span className="celebrate__port" />
          <span className="celebrate__cable" />
          <span className="celebrate__port" />
        </div>
        <p className="celebrate__status" aria-hidden="true">
          {status(moment)}
        </p>
        <h1>{heading(moment)}</h1>
        {moment.kind === 'lesson' && (
          <p className="celebrate__detail">
            {moment.title}
            <strong>+{moment.xp} XP</strong>
          </p>
        )}
        {(moment.kind === 'lab' || moment.kind === 'incident') && (
          <p className="celebrate__detail">
            {moment.title}
            {moment.xp > 0 && <strong>+{moment.xp} XP</strong>}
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
            {moment.goal} XP {moment.per === 'week' ? 'this week' : 'today'}. Streak: {moment.streak} {moment.per}{moment.streak === 1 ? '' : 's'}. Keep going if you like: there's no cap.
          </p>
        )}
        {moment.kind === 'quiz' && (
          <p className="celebrate__detail">
            {moment.right} of {moment.total} right.{' '}
            {moment.passed
              ? `The ${moment.unit} lessons are marked done, and the next device is up.`
              : 'The lessons will get you there, and you can test out again any time.'}
            {moment.xp > 0 && <strong>+{moment.xp} XP</strong>}
          </p>
        )}
        {moment.kind === 'rank' && (
          <p className="celebrate__detail">
            A new rank on your profile. {moment.next ? `Next up: ${moment.next}.` : "It's the top rank for now: new units bring new ranks."}
          </p>
        )}
      </div>
      <footer className="dock">
        <button ref={button} type="button" className="primary" onClick={onContinue}>
          Continue
        </button>
      </footer>
    </div>
  )
}
