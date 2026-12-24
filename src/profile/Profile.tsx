// The learner's profile: streak, XP, rank badges, lessons done, active-days calendar, weekly totals.
import { type Daily, addDays, followedStreak, weekOf, weeklyTotals } from '../engine/daily'
import { type Rank, type StreakMode, ranksIn } from '../engine/engine'
import { GoalPicker } from '../home/Today'
import { AccountPanel } from '../account/AccountPanel'
import { YourData } from '../account/YourData'
import { InstallCard } from '../pwa/InstallCard'
import { ReminderCard } from '../reminders/ReminderCard'
import './Profile.css'

type Props = {
  xp: number
  rank: Rank
  lessonsDone: number
  labsDone: number
  units: { id: string; title: string }[]
  daily: Daily
  today: string
  onPickGoal: (goal: number) => void
  onPickMode: (mode: StreakMode) => void
  onBack: () => void
  /** Set while the app can be installed from here. */
  install?: React.ComponentProps<typeof InstallCard>
  /** null when accounts aren't available (tests, or no backend configured) */
  account?: React.ComponentProps<typeof AccountPanel> | null
  /** null for a guest, or until it's known whether one is set. */
  reminder?: React.ComponentProps<typeof ReminderCard> | null
  yourData?: React.ComponentProps<typeof YourData>
}

const WEEKS = 5
const fmt = (day: string) =>
  new Date(`${day}T00:00:00Z`).toLocaleDateString('en-US', { month: 'short', day: 'numeric', timeZone: 'UTC' })

function nextRankNeeds(p: Props): string {
  const next = p.rank.next
  if (!next) return 'The top rank for now. New units bring new ranks.'
  const parts: string[] = []
  if (p.xp < next.xp) parts.push(`${next.xp - p.xp} more XP`)
  const unit = p.units.find((u) => u.id === next.unit)
  if (unit) parts.push(`finish ${unit.title}`)
  if (p.labsDone < next.labs) parts.push(`${next.labs - p.labsDone} more lab${next.labs - p.labsDone === 1 ? '' : 's'}`)
  return `Next: ${next.name}. ${parts.join(' and ').replace(/^./, (c) => c.toUpperCase())}.`
}

export function Profile(p: Props) {
  const ranks = ranksIn(p.units)
  const earnedIndex = ranks.findIndex((r) => r.name === p.rank.name)
  const { per, streak } = followedStreak(p.daily)
  const goalDays = new Set(p.daily.goalDays)
  const start = addDays(weekOf(p.today), -7 * (WEEKS - 1))
  const weeks = weeklyTotals(p.daily.xpByDay, p.today, 4)
  const most = Math.max(1, ...weeks.map((w) => w.xp))

  return (
    <main className="shell profile">
      <header className="profile__top">
        <button type="button" className="secondary" onClick={p.onBack} aria-label="Back to the map">
          ← Back
        </button>
      </header>

      <section className="profile__rank">
        <p className="profile__label">Rank</p>
        <h1>{p.rank.name}</h1>
        <p className="profile__next">{nextRankNeeds(p)}</p>
      </section>

      {p.account && <AccountPanel {...p.account} />}
      {p.install && <InstallCard {...p.install} />}

      <ul className="profile__stats">
        <li>{streak} {per} streak</li>
        <li>{p.xp} XP</li>
        <li>{p.lessonsDone} lesson{p.lessonsDone === 1 ? '' : 's'} done</li>
      </ul>

      <ol className="badges" aria-label="Ranks">
        {ranks.map((r, i) => {
          const earned = i <= earnedIndex
          return (
            <li key={r.name} className={earned ? 'is-earned' : undefined} aria-label={`${r.name}, ${earned ? 'earned' : 'not yet'}`}>
              <span className="badge__port" aria-hidden="true" />
              <span>{r.name}</span>
            </li>
          )
        })}
      </ol>

      <section>
        <h2 className="profile__h2">Active days</h2>
        <table className="calendar" aria-label="Active days">
          <thead>
            <tr>
              {['M', 'T', 'W', 'T', 'F', 'S', 'S'].map((d, i) => (
                <th key={i} scope="col" aria-hidden="true">
                  {d}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {Array.from({ length: WEEKS }, (_, w) => (
              <tr key={w}>
                {Array.from({ length: 7 }, (_, d) => {
                  const day = addDays(start, w * 7 + d)
                  const hit = goalDays.has(day)
                  const isToday = day === p.today
                  const future = day > p.today
                  const label = `${fmt(day)}${hit ? ', goal hit' : ''}${isToday ? ', today' : ''}`
                  return (
                    <td
                      key={d}
                      aria-label={label}
                      className={`${hit ? 'is-hit' : ''}${isToday ? ' is-today' : ''}${future ? ' is-future' : ''}`}
                    />
                  )
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      <section>
        <h2 className="profile__h2">Weekly XP</h2>
        <ul className="weeks" aria-label="Weekly XP">
          {weeks.map((w) => (
            <li key={w.weekOf} aria-label={`Week of ${fmt(w.weekOf)}: ${w.xp} XP`}>
              <span className="weeks__label">{fmt(w.weekOf)}</span>
              <span className="weeks__bar">
                <span style={{ width: `${(w.xp / most) * 100}%` }} />
              </span>
              <span className="weeks__xp">{w.xp}</span>
            </li>
          ))}
        </ul>
      </section>

      <GoalPicker current={p.daily.goal} onPick={p.onPickGoal} mode={p.daily.mode} onPickMode={p.onPickMode} />
      {p.reminder && <ReminderCard {...p.reminder} />}

      {p.yourData && <YourData {...p.yourData} />}
    </main>
  )
}
