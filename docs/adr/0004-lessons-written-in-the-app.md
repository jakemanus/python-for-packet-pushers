# 0004: Lessons written in the app

Decision (2026-12-24, Claude, for #29): "My lessons" is a form-based editor. A draft is checked and turned into a playable lesson by the content pipeline's own Python (`content/pfpp`), running in Pyodide, so a lesson that passes in the app also passes CI. Drafts are saved in the event log as `lesson_saved` and `lesson_deleted` events, and the last save wins. They earn no XP. A finished lesson reaches the course for everyone as a Python file through a normal pull request.

Considered: rewriting the rules in TypeScript (two sets of rules that drift apart); a drafts table in Supabase (a live migration plus its own offline store and sync, for what the event log already does); publishing from the app straight to other learners (needs moderation, and nobody else is using it yet).
Consequences: drafts work offline, sync and export with no backend change. Each save stores the whole lesson, so the app saves on leaving a lesson, not on every edit. Deleted lessons stay in the log until the account is deleted. If two devices edit one lesson at once, the later save replaces the earlier one.
