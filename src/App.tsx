import { useEffect, useState } from 'react'
import './App.css'
import { type Course, fetchCourse } from './course/course'
import { SkillMap } from './home/SkillMap'

type Props = { load?: () => Promise<Course> }

export default function App({ load = fetchCourse }: Props) {
  const [course, setCourse] = useState<Course | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [selectedId, setSelectedId] = useState<string | null>(null)

  useEffect(() => {
    let live = true
    load()
      .then((c) => live && setCourse(c))
      .catch((e: unknown) => live && setError(e instanceof Error ? e.message : String(e)))
    return () => {
      live = false
    }
  }, [load])

  const selected = course?.units.find((u) => u.id === selectedId) ?? course?.units[0]
  const firstLesson = selected?.lessons[0]

  return (
    <main className="shell">
      <header className="masthead">
        <h1>Python for Packet Pushers</h1>
        <p className="tagline">Bring each link up by finishing the device below it.</p>
      </header>

      <section className="map-area">
        {error && (
          <p role="alert" className="notice">
            Couldn't load the lessons. Check your connection and reopen the app. ({error})
          </p>
        )}
        {!course && !error && <p className="notice">Loading lessons…</p>}
        {course && selected && (
          <>
            <SkillMap units={course.units} selectedId={selected.id} onSelect={setSelectedId} />
            <h2 className="lessons-heading">{selected.title}</h2>
            {selected.lessons.length === 0 ? (
              <p className="notice">Lessons for {selected.title} are on the way.</p>
            ) : (
              <ol className="lessons">
                {selected.lessons.map((l) => (
                  <li key={l.id}>
                    <span>{l.title}</span>
                    <span className="lessons__meta">{l.minutes} min</span>
                  </li>
                ))}
              </ol>
            )}
          </>
        )}
      </section>

      <footer className="dock">
        {firstLesson && (
          <button type="button" className="primary">
            Start: {firstLesson.title}
          </button>
        )}
      </footer>
    </main>
  )
}
