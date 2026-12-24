// Today's incident ticket on the home screen: one real-world puzzle a day for bonus XP.
import { XP } from '../engine/config'
import type { Incident } from '../engine/incident'
import './IncidentCard.css'

type Props = {
  title: string
  status: Incident['status']
  needs: string // title of the unit that opens the tickets
  onOpen: () => void
  disabled: boolean
}

export function IncidentCard({ title, status, needs, onOpen, disabled }: Props) {
  return (
    <section className={`incident incident--${status}`} aria-label="Today's incident ticket">
      <div className="incident__text">
        <p className="incident__kind">Today's incident ticket</p>
        {status === 'locked' ? (
          <p className="incident__note">Finish {needs} to get a new one every day, worth {XP.incident} XP.</p>
        ) : (
          <>
            <h2>{title}</h2>
            <p className="incident__note">{status === 'closed' ? 'Closed. The next one opens at midnight.' : `+${XP.incident} XP`}</p>
          </>
        )}
      </div>
      {status === 'open' && (
        <button type="button" className="secondary incident__open" onClick={onOpen} disabled={disabled}>
          Open ticket
        </button>
      )}
    </section>
  )
}
