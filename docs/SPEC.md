# Spec: Pythernet (v1)

Status: approved by Jake, 2026-12-19. Built from three grilling rounds (Q1 to Q18) and a one-question-at-a-time spec grilling (S1 to S10).

## Problem Statement

I'm a network engineer learning Python. Apps like Mimo and Brilliant are fun and keep me coming back, but they cost a subscription and they teach Python through games and generic examples, so I can't see how it applies to my job. The Python course I built for my CoreWeave interview prep is network-focused and has real exercises with checkers, but it's a set of static pages and scripts that need a laptop and PowerShell. I can't pick it up for five minutes on my phone, and nothing pulls me back to it every day.

## Solution

**Pythernet** is a free, installable app (a PWA) I open from my Android home screen or my PC browser. It teaches Python entirely through network engineering: parsing `show` output, BGP tables, config audits, JSON from eAPI, Jinja templates. Short lessons mix tap-based exercises that work one-handed on a phone with a real code editor that runs real Python on the device. XP, a daily goal, streaks, ranks and a skill map drawn as a network topology keep me motivated. I sign in with Google and my progress follows me between phone and PC. It's built so other people can use it too, but launches for me first.

## User Stories

### Getting started
1. As a new learner, I want to open the app and start the first lesson without signing up, so that I can try it before committing.
2. As a new learner, I want a one-screen intro that shows what I'll be able to do (parse a real `show interfaces status`), so that I know why it's worth it.
3. As a new learner, I want to pick a daily goal (Casual ~5 min, Regular ~10 min, Serious ~20 min), so that the app fits my day.
4. As an Android user, I want to install the app to my home screen from Chrome, so that it opens full screen like a normal app.
5. As a learner, I want the app to work offline after the first load, so that I can practice on a plane or in a data center with no signal.

### Accounts and sync
6. As a guest, I want my progress saved on the device, so that I don't lose it if I never sign in.
7. As a guest, I want to sign in with Google in one tap, so that I can save my progress to an account.
8. As someone without Google, I want to sign in with an emailed link, so that I don't need a password.
9. As a guest who signs in, I want my on-device progress merged into my account, so that I don't start over.
10. As a signed-in learner, I want progress I make on my phone to show up on my PC, and the other way round, so that I can switch devices freely.
11. As a learner who practiced offline, I want my progress to sync when I'm back online, so that nothing is lost.
12. As a learner, I want to sign out and delete my account and data, so that I'm in control of it.
13. As a learner, I want nobody else to be able to read or change my progress, so that my data is private.

### Learning
14. As a learner, I want the course split into units shaped like a network (Access, Distribution, Core, Automation), so that I can see where I am.
15. As a learner, I want each lesson to take 3 to 8 minutes, so that it fits in a short break.
16. As a learner, I want a short plain-words explanation with a real network example and its true output, so that I understand before I try.
17. As a phone user, I want tap-to-fill-the-blank exercises, so that I can write code without a keyboard.
18. As a phone user, I want put-the-lines-in-order exercises, so that I learn program structure with taps.
19. As a learner, I want predict-the-output exercises on real device output, so that I learn to read code.
20. As a learner, I want spot-the-bug exercises taken from the real mistakes in my old course, so that I learn to debug.
20a. As a learner, I want "Another way" steps that show 2 or 3 equivalent ways to write the same thing side by side (separate variables vs chained methods like `line.strip().split()`, loops vs comprehensions), so that code written in a style I haven't seen doesn't confuse me.
20b. As a learner, after I pass a code step, I want to see other correct solutions next to mine, so that I learn alternatives when they make sense.
20c. As a learner, I want review cards that ask me to rewrite an old answer in a different style, so that I can read and write every common style.
20d. As a learner who already knows some material, I want a test-out quiz to skip ahead within a unit, so that I don't redo basics.
21. As a learner, I want a code editor with Python syntax highlighting and a quick-insert key bar (`:` `()` `[]` `""` indent), so that typing code on a phone is bearable.
22. As a learner, I want my code run as real Python on my device and checked against tests, so that I know it really works.
23. As a learner, I want check results that say which check failed and what my code produced versus what was expected, so that I can fix it.
24. As a learner, I want hints revealed one at a time, so that I get just enough help.
25. As a learner, I want to see the answer after I've tried, so that I'm never stuck.
26. As a learner, I want `print()` output and Python errors shown in a console panel, so that I learn to read tracebacks.
27. As a learner, I want the 8 practice labs (interface status, BGP, config audit, logs, debug, inventory, overlap, ARP/MAC) as longer "lab" challenges, so that I practice realistic, whole-task problems.
28. As a learner on a PC, I want the editor to feel like a normal coding editor, so that longer sessions are comfortable.

### Motivation
28a. As a learner, I want no daily cap: the goal is a minimum, and I can keep going for hours, so that big days are never limited.
29. As a learner, I want XP for each completed exercise, lesson and lab, so that I feel progress.
30. As a learner, I want a streak that grows each day I hit my daily goal, so that I build a habit.
31. As a learner, I want to earn a streak freeze for each full week I complete (bank up to 2) that's used automatically on a missed day, so that one bad day doesn't wipe my streak.
32. As a learner, I want wrong answers to cost nothing and come back later, so that I'm never locked out of practice (no hearts).
33. As a learner, I want a skill map where finishing a unit "brings the link up" to the next device, so that progress feels like building a network.
34. As a learner, I want ranks (NOC Tech, Network Engineer, Senior Network Engineer, Automation Engineer) earned by XP and units, so that I have long-term goals.
35. As a learner, I want a daily review session built from things I got wrong or haven't seen in a while (spaced repetition), so that I actually remember.
36. As a learner, I want the old recall drills to return as review at rising difficulty levels, so that I can write the core parsing recipe from memory.
37. As a learner, I want a daily "incident ticket" (a real-world parsing puzzle) worth bonus XP, so that each day has something new.
38. As a learner, I want a small celebration when I finish a lesson, hit my goal or rank up, so that it feels rewarding.
39. As a learner, I want a profile page with streak, XP, rank, lessons done and a calendar of active days, so that I can see how far I've come.

### Look and feel
40. As a phone user, I want large tap targets and the main buttons in thumb reach at the bottom, so that I can use it one-handed.
41. As a learner, I want a dark NOC/terminal look with monospace for code and device output, so that it feels like my world.
42. As a learner, I want it to respect reduced-motion settings and be readable in sunlight, so that it's accessible.

## Implementation Decisions

- **Language split (ADR 0001).** App in TypeScript: React + Vite, installable PWA with offline caching. Learner code runs as real CPython in the browser via Pyodide inside a Web Worker, so the UI never freezes and a runaway loop can be stopped by killing the worker (timeout). Course content, checkers and the content build stay in Python.
- **Backend (ADR 0002).** Supabase: Google OAuth and email magic link, Postgres with row-level security so each user can only touch their own rows. Free tier. A scheduled GitHub Action pings it so the free project never pauses.
- **Hosting.** Static app on GitHub Pages, deployed by GitHub Actions on merge to main.
- **Modules:**
  - *Content pipeline (Python).* Authoring files define Units > Lessons > Steps and Labs. A build script validates every step (reference answers must pass their own checks, like today's `run_self_test`) and exports one versioned `course.json`. The existing `lessons.py`, `exercises.py`, `cw.py` and `twists.py` are migrated into this format; tap exercises are authored alongside.
  - *Python runner.* One interface: run(code, checks, timeout) → { stdout, error, checkResults[] }. Implemented over a Pyodide worker. Checks keep today's `check(name, got, expected)` style.
  - *Progress engine (pure TypeScript, no UI, no I/O).* The deep module at the heart of the app. Input: the course, the learner's event log (step answered right/wrong, lesson completed, day boundary) and the current date. Output: XP, rank, streak and freezes, daily-goal progress, unlocked units, the review queue and today's incident ticket. Deterministic, so it is fully unit-testable.
  - *Progress store.* One interface with two implementations: on-device (IndexedDB) and Supabase. Progress is stored as an append-only event log, so merging guest progress and syncing offline devices is a union of events, with no conflicts to resolve.
  - *UI.* Screens: Home/skill map, Lesson player (one step per screen), Editor/Lab, Review, Profile, Sign-in. Mockups go to Jake before real screens are built.
- **Data model (sketch):** `profiles(user_id, display_name, daily_goal, created_at)`, `events(id uuid, user_id, type, payload jsonb, occurred_at, device_id)`. RLS: `user_id = auth.uid()` on everything.
- **Lesson shape (S1, S5b).** Seven step types: explain, tap-fill, reorder, predict-output, spot-the-bug, another-way, code. A typical lesson: explain, 2 or 3 tap steps, ending in one real code step (every lesson ends in code). PC can offer more code steps.
- **Course map (S2).** Access = print/variables, strings, lists, loops, if. Distribution = filtering show output, dicts, counting, functions, files, reading errors. Core = configs, config checks, bad input, debugging, JSON, nested JSON, Jinja. Automation = the 8 labs as boss challenges, home of future units. Each old lesson becomes 1 or 2 new lessons (~30 in v1). Units unlock in order; lessons in order within a unit, with a test-out quiz to skip ahead. Lessons have permanent IDs so content edits never lose progress.
- **XP (S3).** Tap step 5, code step 10, lesson bonus 10, lab 50, incident ticket 25, review session 15. +50% for right on first try. Wrong answers still earn base XP once right. All values in one config.
- **Daily goal and streak (S3, S6).** Goals Casual 20 / Regular 40 / Serious 80 XP, changeable anytime. The goal is a floor, never a cap. Day = device local midnight to midnight (follows device time zone). A day counts once the goal is hit. Freezes (max 2 banked) are earned by each full week completed and by any day at 3x goal; a missed day uses one automatically. Streak repair: once a month, doing 2x goal the day after a break restores it. Profile shows weekly totals. Optional weekly mode (#27): the goal is 5 daily goals per Monday-to-Sunday week, and the streak counts weeks.
- **Ranks (S4).** NOC Tech (start); Network Engineer = 500 XP + Access; Senior Network Engineer = 1,500 XP + Distribution; Automation Engineer = 3,500 XP + Core + 4 labs. Full-screen promotion moment and profile badge. Higher tiers (#28): Senior Automation Engineer = 5,500 XP + IP addresses; Principal Network Engineer = 8,000 XP + Netmiko; Network Automation Architect = 11,000 XP + the REST APIs unit. Each appears once its unit is in the course.
- **Spaced review (S5).** Wrong steps and completed code steps become review cards. Leitner boxes at 1, 3, 7, 14, 30 days; right moves up, wrong resets to box 1; past box 5 = mastered. Daily review capped at 10 cards. Recall drills enter as cards that level up through their 5 levels. Cards are re-presented in a different step type where possible.
- **Hints and answers (S7).** Up to 3 progressive hints; hints keep base XP but lose the first-try bonus. Show answer after one real attempt; then the learner retypes and runs it for half XP and the card goes into review. Failed checks show the check name, got vs expected, stdout and the full traceback.
- **Phone editor (S8).** Key bar above the keyboard (Tab, : ( ) [ ] { } " . _ = #, undo), auto-indent after a colon, auto-close brackets and quotes, syntax colours, autocorrect and capitalisation off, Run and Check in thumb reach, output slides up from the bottom. Ctrl+Enter to run on PC. Labs suggest PC on phone but stay available.
- **Account data (S9).** Stores display name, email, daily goal and the event log only; no analytics in v1. Export my data (JSON) and Delete my account. RLS plus an automated cross-user access test.

## Testing Decisions

- Good tests check behaviour through a module's public interface, never its internals.
- **Main seam: the progress engine.** Most rules (streaks across time zones and missed days, freezes, unlocks, review scheduling, XP) get Vitest tests that feed an event log and a date and assert the result. Written test-first.
- **Content pipeline:** pytest. Every reference answer passes its checks, every step validates against the schema, and the exported JSON is stable. CI fails on broken content. (Prior art: `exercises.py` `run_self_test`, `verify_kit.py`.)
- **Python runner:** a few integration tests against real Pyodide (passing code, a failing check, an exception, an infinite-loop timeout).
- **Progress store:** one shared contract test suite run against both implementations (Supabase via its local dev stack in CI), plus a test that one user can't read another user's events.
- **End-to-end:** Playwright on a Pixel-sized viewport: guest completes the first lesson, signs in, progress persists; the app works offline after first load.
- CI on every pull request: lint, typecheck, unit, content and e2e tests.

## Out of Scope (v1)

- Leaderboards, friends, leagues and any social features.
- Play Store listing (possible later as a Trusted Web Activity for a one-time $25).
- iPhone-specific polish (it should work, but Android Chrome and desktop are the targets).
- New content beyond the existing course (regex, `ipaddress`, Netmiko, REST APIs come next).
- Push notifications for streak reminders (first thing after v1).
- An authoring UI for content (content is edited as Python files). Added after v1 as My lessons: see ADR 0004.
- Paid features of any kind.

## Further Notes

- The app was first called "Python for Packet Pushers". It was renamed Pythernet on 2026-12-24 because Packet Pushers is an active networking media brand (#31). The repository and web address followed on 2026-12-26 (`jakemanus.github.io/pythernet/`). The on-device database keeps the old name so saved progress carries on.
- Existing CoreWeave-Prep files stay untouched; the new repo copies and migrates content from them.
