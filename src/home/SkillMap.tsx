import type { Unit } from '../course/course'
import './SkillMap.css'

type Props = { units: Unit[]; selectedId: string; onSelect: (id: string) => void }

/** The course drawn as a network: Access at the bottom (near your thumb), Automation at the top. */
export function SkillMap({ units, selectedId, onSelect }: Props) {
  const topDown = [...units].reverse()
  return (
    <ol className="skill-map" aria-label="Skill map">
      {topDown.map((unit, i) => (
        <li key={unit.id} className="skill-map__item">
          {i > 0 && (
            <span className="skill-map__link" aria-hidden="true">
              Gi0/{topDown.length - i}
            </span>
          )}
          <button
            type="button"
            className="device"
            aria-pressed={unit.id === selectedId}
            onClick={() => onSelect(unit.id)}
          >
            <span className="device__labels">
              <span className="device__host">{unit.host}</span>
              <span className="device__name">{unit.title}</span>
            </span>
            <span className="device__ports" aria-label={`${unit.lessons.length} lessons`}>
              {unit.lessons.map((l) => (
                <span key={l.id} className="device__port" />
              ))}
            </span>
          </button>
        </li>
      ))}
    </ol>
  )
}
