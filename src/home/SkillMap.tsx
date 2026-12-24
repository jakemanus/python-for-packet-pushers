import type { Unit } from '../course/course'
import type { Progress } from '../engine/engine'
import './SkillMap.css'

type Props = { units: Unit[]; progress: Progress; selectedId: string; onSelect: (id: string) => void }

/** The course drawn as a network: Access at the bottom (near your thumb), the newest units at the top. */
export function SkillMap({ units, progress, selectedId, onSelect }: Props) {
  const topDown = [...units].reverse()
  return (
    <ol className="skill-map" aria-label="Skill map">
      {topDown.map((unit, i) => {
        const status = progress.units[unit.id]
        // The link drawn above this device joins it to the one above; it comes up when this device is done.
        const linkUp = status === 'done'
        const port = topDown.length - i
        return (
          <li key={unit.id} className="skill-map__item">
            {i > 0 && (
              <span className={`skill-map__link${linkUp ? ' is-up' : ''}`}>
                Gi0/{port} {linkUp ? 'up' : 'down'}
              </span>
            )}
            <button
              type="button"
              className={`device is-${status}`}
              aria-pressed={unit.id === selectedId}
              aria-label={`${unit.title}, ${status === 'current' ? 'in progress' : status}`}
              onClick={() => onSelect(unit.id)}
            >
              <span className="device__labels">
                <span className="device__host">{unit.host}</span>
                <span className="device__name">{unit.title}</span>
              </span>
              <span className="device__ports" aria-hidden="true">
                {unit.lessons.map((l) => {
                  const cls = progress.completedLessons.has(l.id)
                    ? ' is-done'
                    : progress.nextLesson?.lessonId === l.id
                      ? ' is-next'
                      : ''
                  return <span key={l.id} className={`device__port${cls}`} />
                })}
              </span>
            </button>
          </li>
        )
      })}
    </ol>
  )
}
