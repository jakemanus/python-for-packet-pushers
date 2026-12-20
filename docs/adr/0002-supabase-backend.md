# 0002: Supabase for accounts and sync

Decision (2026-12-19, Jake): Supabase (Postgres + Auth) on the free tier. Google sign-in and email magic link; row-level security; progress stored as an append-only event log.

Considered: Firebase Spark (no inactivity pause, but NoSQL and Google lock-in).
Consequences: free projects pause after a week idle; a scheduled ping prevents it. Free limits (50k MAU, 500 MB) are far above expected use.
