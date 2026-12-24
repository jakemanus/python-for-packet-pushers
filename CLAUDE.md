# Python for Packet Pushers

A phone-first, gamified app that teaches Python through network engineering. Read `docs/SPEC.md` (also issue #1) and `GLOSSARY.md` before working, and the ADRs in `docs/adr/`.

## Stack

- App: TypeScript, React, Vite, installable PWA (`vite-plugin-pwa`). Learner code runs as real Python via Pyodide in a Web Worker.
- Content: authored in Python, validated and exported to JSON by the content pipeline (arrives with #4).
- Backend: Supabase (auth + Postgres with row-level security), arrives with #14.
- Hosting: GitHub Pages, deployed by `.github/workflows/deploy.yml` on merge to `main`.

## Commands

- `npm run dev`: local dev server
- `npm test`: unit tests (Vitest)
- `npm run test:e2e`: end-to-end tests (Playwright, Pixel 7 viewport). Set `PW_CHROMIUM_PATH` to use a preinstalled Chromium.
- `npm run test:e2e:supabase`: lesson, email sign-in and reload against a local Supabase (`npx supabase start`, then export `npx supabase status -o env`)
- `npm run lint`, `npm run typecheck`

## How we work

- One GitHub issue = one pull request. Branch `feat/<issue>-<slug>`. Claude squash-merges its own PRs once CI is green (Jake asked for this on 2026-12-20); never merge on red.
- Test-first for behaviour (Matt Pocock `tdd` skill): test through public interfaces, never internals.
- The progress engine stays pure (no UI, no I/O) and is the main test seam.
- Keep XP, goal and rank numbers in one config.
- Never lose learner progress: lesson IDs are permanent.

## Agent skills

### Issue tracker

GitHub Issues on jakemanus/python-for-packet-pushers. See `docs/agents/issue-tracker.md`.

### Domain docs

Single-context: `GLOSSARY.md` at the root and `docs/adr/`. See `docs/agents/domain.md`.

## Content

- Lessons live in `content/course/` as Python. `npm run content` validates and regenerates `public/course.json` (commit it). CI fails if it's stale.
- `npm run test:content` runs the content tests: every reference answer must pass its own checks, every lesson ends with a code step, ids are unique.
- `content/pfpp/harness.py` is the check runner; it is shipped inside `course.json` and runs in Pyodide too, so it may only use the standard library.
- Daily incident tickets live in `content/course/incidents.py`, one a day in turn. They open after Access, so each must be solvable with Access skills plus what its own prompt explains. Add new ones at the end of the list.
- Every question stands alone, because review and quizzes show it without its lesson. Assume no knowledge: say the exact result wanted (and what goes wrong, for spot-the-bug), and put every Python rule needed to answer in `note`, without giving the answer away. `setup` is always shown to the learner; use `given` when the raw setup isn't readable (files, sample text).
- Rewrite cards (`content/course/rewrites.py`) start from a lesson step's solution and ask for another style; review shows them in `REVIEW.rewriteBoxes`. Styles are checked by parsing the code (`STYLES` in the harness). If you change a lesson solution, its rewrite may need its text swaps updated: the build says which.
- Libraries that need a network (Netmiko, requests) are simulated: `content/sim/<name>.py` is importable in every lesson, ships inside `course.json`, and starts fresh on every run. Copy the real library's names, arguments and exceptions, use only the standard library, and tell the learner the devices are simulated.
- My lessons (`src/author/`) is the in-app editor. Its rules are `content/pfpp/authoring.py`, which runs in Pyodide with the rest of `content/pfpp`, so those files may only use the standard library. A lesson's Python file from the app goes in `content/course/<unit>/` as is; keep its ids.
