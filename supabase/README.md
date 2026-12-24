# Supabase

This directory holds the local configuration for your Supabase project, along with the migrations, functions, and seed data you add over time. Commit it to version control, but leave out local CLI state such as `.temp/` and any file with secrets, like `functions/.env`.

Run `supabase --help` to see what the CLI can do, or read the [local development guide](https://supabase.com/docs/guides/local-development).

[Supabase](https://supabase.com) is an open source Postgres development platform.

## Streak reminders

- `public.reminders` has a row per device. Every 15 minutes `pg_cron` runs `send_due_reminders()`, which calls the `streak-reminders` function when someone's time has come.
- The function decides with the app's own engine (`src/engine/reminder.ts`), so a change to streak rules changes the reminders too. Engine files it uses must import with their `.ts` endings, or the function won't start.
- There are no secrets to set up. The database makes the secret it calls with, and the function makes the signing (VAPID) keys on its first run; both stay in `private.reminder_config`. Don't replace the signing keys: every device would have to turn reminders on again.
- `seed.sql` points a local stack at its own function. After changing the function locally, run `npx supabase stop` and `start` if the change isn't picked up.
- To see what happened: the function's logs in the Supabase dashboard, `net._http_response`, and `cron.job_run_details`.

## Sign-in emails

`templates/sign_in.html` is the sign-in email: a link, plus a code for the installed iPhone app, where links open Safari instead. The local stack reads it from `config.jsonc`. In the live project, paste it into both **Magic link or OTP** and **Confirm sign up** under Authentication > Email Templates in the Supabase dashboard whenever it changes.
