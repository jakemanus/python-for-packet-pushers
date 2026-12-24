// Checks a draft with the course's own Python rules: content/pfpp runs in Pyodide, exactly as CI runs it.
import type { Lesson } from '../course/course'
import type { PythonRunner } from '../lesson/LessonPlayer'
import type { LessonDraft } from './drafts'

export type Problem = { /** the step's id, or '' for the lesson as a whole */ step: string; message: string }
/** What review() in content/pfpp/authoring.py returns. */
export type Review = { problems: Problem[]; lesson: Lesson | null; python: string }

const files = import.meta.glob<string>(['../../content/pfpp/*.py', '../../content/sim/*.py'], { query: '?raw', import: 'default', eager: true })
const sources = JSON.stringify(Object.fromEntries(Object.entries(files).map(([path, text]) => [path.replace('../../content/', ''), text])))

// The answer goes on the last line, after anything else that was printed.
const REVIEW = `
import json, os, sys, tempfile
if "pfpp.authoring" not in sys.modules:
    root = tempfile.mkdtemp()
    with open("sources.json", encoding="utf-8") as fh:
        for name, text in json.load(fh).items():
            path = os.path.join(root, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as out:
                out.write(text)
    sys.path.insert(0, root)
from pfpp.authoring import review
with open("draft.json", encoding="utf-8") as fh:
    draft = json.load(fh)
print("\\n" + json.dumps(review(draft)))
`

export async function checkLesson(runner: PythonRunner, draft: LessonDraft): Promise<Review> {
  const result = await runner.run({ code: REVIEW, checks: '', files: { 'sources.json': sources, 'draft.json': JSON.stringify(draft) } })
  if (result.error?.type === 'Timeout') throw new Error('Some code in this lesson never finishes. Look for a loop that never ends.')
  if (result.error) throw new Error(result.error.message)
  return JSON.parse(result.stdout.trimEnd().split('\n').at(-1)!) as Review
}
