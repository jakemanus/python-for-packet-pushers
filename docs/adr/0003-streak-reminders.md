# 0003: Streak reminders sent from Supabase

Decision (2026-12-24, Claude, for #20): Web Push from a Supabase Edge Function, started by `pg_cron`. The function imports the app's progress engine to decide whether there's anything to say, so streak rules live in one place. Push encryption is written with Web Crypto (checked against the RFC 8291 example) instead of a library, which leaves the function with no dependencies.

Considered: a GitHub Actions schedule (runs late, needs secrets kept in two places); Firebase Cloud Messaging (another account and SDK, for the same delivery); notifications scheduled on the device (browsers don't offer this).
Consequences: only signed-in learners get reminders, because the server reads the synced event log. Progress made offline and not yet synced can still get a reminder.
