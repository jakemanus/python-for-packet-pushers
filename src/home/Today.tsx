// Today's XP against the daily goal (a ring that can run past full), the streak, and the goal picker.
import { GOALS } from '../engine/config'
import type { Daily } from '../engine/daily'
import './Today.css'

const CHOICES = [
  { goal: GOALS.casual, name: 'Casual', time: 'about 5 min a day' },
  { goal: GOALS.regular, name: 'Regular', time: 'about 10 min a day' },
  { goal: GOALS.serious, name: 'Serious', time: 'about 20 min a day' },
]

export function GoalPicker({ current, onPick }: { current?: number; onPick: (goal: number) => void }) {
  return (
    <section className="goal-picker" role="group" aria-label="Daily goal">
      <h2>Pick a daily goal</h2>
      <p className="goal-picker__note">It's a minimum, not a limit. Keep going as long as you like, and change it anytime.</p>
      <div className="goal-picker__options">
        {CHOICES.map((c) => (
          <button
            key={c.goal}
            type="button"
            className={`goal-option${current === c.goal ? ' is-current' : ''}`}
            aria-pressed={current === c.goal}
            onClick={() => onPick(c.goal)}
          >
            <span className="goal-option__name">{c.name}</span>
            <span className="goal-option__xp">{c.goal} XP</span>
            <span className="goal-option__time">{c.time}</span>
          </button>
        ))}
      </div>
    </section>
  )
}

const R = 20
const C = 2 * Math.PI * R

export function TodayStatus({ daily, onOpenGoal }: { daily: Daily; onOpenGoal: () => void }) {
  const { xp, goal, met } = daily.today
  const share = Math.min(1, xp / goal)
  return (
    <div className="today">
      <button type="button" className="today__ring" onClick={onOpenGoal} aria-label={`${xp} of ${goal} XP today. Change daily goal`}>
        <svg viewBox="0 0 48 48" width="48" height="48" aria-hidden="true">
          <circle cx="24" cy="24" r={R} className="ring__track" />
          {share > 0 && (
            <circle
              cx="24" cy="24" r={R} className={`ring__fill${met ? ' is-met' : ''}`}
              strokeDasharray={`${share * C} ${C}`} transform="rotate(-90 24 24)"
            />
          )}
        </svg>
        <span className="today__nums">
          <strong>{xp}</strong>/{goal}
        </span>
      </button>
      <div className="today__streak">
        <span className="today__days">{daily.streak} day streak</span>
        <span className="today__freezes">
          {daily.freezes === 0 ? 'No freezes banked' : `${daily.freezes} freeze${daily.freezes === 1 ? '' : 's'} banked`}
        </span>
      </div>
    </div>
  )
}
