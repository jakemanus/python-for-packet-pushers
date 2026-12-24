// Shape of public/course.json, produced by the Python content pipeline (content/pfpp/build.py).
// Ids are permanent: progress is stored against them.

export type ExplainStep = { id: string; type: 'explain'; body: string; example?: string; example_output?: string }
/** What a question shows besides itself, so nothing it relies on is hidden. */
type Shown = {
  /** the Python rules it relies on; trusted HTML from our own content pipeline */
  note?: string
  /** starting values, files and sample data, by label */
  given?: Record<string, string>
}
export type TapFillStep = Shown & { id: string; type: 'tap_fill'; prompt: string; code: string; tokens: string[]; answer: string[]; setup?: string }
export type ReorderStep = Shown & { id: string; type: 'reorder'; prompt: string; lines: string[]; setup?: string }
export type PredictStep = Shown & { id: string; type: 'predict'; prompt: string; code: string; options: string[]; answer: number; setup?: string }
export type SpotBugStep = Shown & {
  id: string; type: 'spot_bug'; prompt: string; code: string; bug_line: number; fixed_line: string; explanation: string; setup?: string
}
export type AnotherWayStep = Shown & {
  id: string; type: 'another_way'; prompt: string; setup: string; target: string; reference: string
  /** what the reference leaves in target, e.g. msg = 'hi' */
  result?: string
  variants: { code: string; same: boolean; why: string }[]; when_to_use: string
}
export type CodeStep = Shown & {
  id: string; type: 'code'; prompt: string; starter: string; solution: string; checks: string
  hints: string[]; alternatives: string[]; setup?: string
  /** rewrite cards only: which style to pick when, shown after passing */
  when_to_use?: string
}
/** A review card: the old answer to code step `of` as the starter, to write again in another style. */
export type Rewrite = CodeStep & { of: string; when_to_use: string }
export type Step = ExplainStep | TapFillStep | ReorderStep | PredictStep | SpotBugStep | AnotherWayStep | CodeStep

export type Lesson = { id: string; title: string; minutes: number; steps: Step[] }
export type Lab = {
  id: string; title: string; prompt: string; files: Record<string, string>
  starter: string; solution: string; checks: string; hints: string[]
}
export type Unit = { id: string; title: string; host: string; lessons: Lesson[]; labs: Lab[]; quiz?: Step[] }
export type Drill = { id: string; title: string; levels: CodeStep[] }
export type Course = {
  version: number; harness: string; units: Unit[]; drills?: Drill[]; drills_unlock_after?: string; rewrites?: Rewrite[]
  /** The daily incident tickets: same shape as a lab, one a day in turn. */
  incidents?: Lab[]; incidents_unlock_after?: string
}

function fail(why: string): never {
  throw new Error(`course.json: ${why}`)
}

/** Light structural check so a bad deploy fails loudly instead of rendering nonsense. */
export function parseCourse(data: unknown): Course {
  const c = data as Partial<Course>
  if (!c || typeof c.version !== 'number') fail('missing version')
  if (!Array.isArray(c.units)) fail('missing units')
  for (const u of c.units) {
    if (typeof u?.id !== 'string') fail('unit without id')
    if (!Array.isArray(u.lessons)) fail(`unit ${u.id} has no lessons list`)
    for (const l of u.lessons) {
      if (typeof l?.id !== 'string' || !Array.isArray(l.steps)) fail(`bad lesson in unit ${u.id}`)
    }
  }
  return c as Course
}

export async function fetchCourse(base: string = import.meta.env.BASE_URL, fetcher: typeof fetch = fetch): Promise<Course> {
  const res = await fetcher(`${base}course.json`)
  if (!res.ok) fail(`download failed (${res.status})`)
  return parseCourse(await res.json())
}
