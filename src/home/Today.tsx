// XP against the goal for today or this week (a ring that can run past full), the streak, and the goal picker.
import { GOALS, STREAK } from '../engine/config'
import { type Daily, followedStreak } from '../engine/daily'
import type { StreakMode } from '../engine/engine'
import './Today.css'

const CHOICES = [
  { goal: GOALS.casual, name: 'Casual', minutes: 5 },
  { goal: GOALS.regular, name: 'Regular', minutes: 10 },
  { goal: GOALS.serious, name: 'Serious', minutes: 20 },
]

const MODES: { mode: StreakMode; name: string; detail: string }[] = [
  { mode: 'daily', name: 'Days', detail: 'reach the goal every day' },
  { mode: 'weekly', name: 'Weeks', detail: `any days you like, ${STREAK.weeklyGoalDays} daily goals a week` },
]

type GoalPickerProps = {
  current?: number
  onPick: (goal: number) => void
  mode?: StreakMode
  /** Offers the choice between a daily and a weekly streak. */
  onPickMode?: (mode: StreakMode) => void
}

export function GoalPicker({ current, onPick, mode = 'daily', onPickMode }: GoalPickerProps) {
  const weekly = mode === 'weekly'
  const days = weekly ? STREAK.weeklyGoalDays : 1
  const name = weekly ? 'weekly goal' : 'daily goal'
  return (
    <section className="goal-picker" role="group" aria-label={name.replace(/^./, (c) => c.toUpperCase())}>
      <h2>Pick a {name}</h2>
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
            <span className="goal-option__xp">{c.goal * days} XP</span>
            <span className="goal-option__time">about {c.minutes * days} min a {weekly ? 'week' : 'day'}</span>
          </button>
        ))}
      </div>
      {onPickMode && (
        <>
          <h3 id="streak-mode">Count my streak in</h3>
          <div className="goal-picker__modes" role="group" aria-labelledby="streak-mode">
            {MODES.map((m) => (
              <button
                key={m.mode}
                type="button"
                className={`goal-option goal-option--mode${mode === m.mode ? ' is-current' : ''}`}
                aria-pressed={mode === m.mode}
                onClick={() => onPickMode(m.mode)}
              >
                <span className="goal-option__name">{m.name}</span>
                <span className="goal-option__time">{m.detail}</span>
              </button>
            ))}
          </div>
        </>
      )}
    </section>
  )
}

const R = 20
const C = 2 * Math.PI * R

export function TodayStatus({ daily, onOpenGoal }: { daily: Daily; onOpenGoal: () => void }) {
  const { per, xp, goal, met, streak } = followedStreak(daily)
  const share = Math.min(1, xp / goal)
  return (
    <div className="today">
      <button type="button" className="today__ring" onClick={onOpenGoal} aria-label={`${xp} of ${goal} XP ${per === 'week' ? 'this week' : 'today'}. Change goal`}>
        <svg viewBox="0 0 48 48" width="48" height="48" aria-hidden="true">
          <circle cx="24" cy="24" r={R} className="ring__track" />
          {share > 0 && (
            <circle
              cx="24" cy="24" r={R} className={`ring__fill${met ? ' is-met' : ''}`}
              strokeDasharray={`${share * C} ${C}`} transform="rotate(-90 24 24)"
            />
          )}
        </svg>
        <span className={`today__nums${`${xp}/${goal}`.length > 5 ? ' today__nums--stacked' : ''}`}>
          <strong>{xp}</strong>/{goal}
        </span>
      </button>
      <div className="today__streak">
        <span className="today__days">{streak} {per} streak</span>
        <span className="today__freezes">
          {per === 'week' ? `${daily.today.xp} XP today` : daily.freezes === 0 ? 'No freezes banked' : `${daily.freezes} freeze${daily.freezes === 1 ? '' : 's'} banked`}
        </span>
      </div>
    </div>
  )
}
