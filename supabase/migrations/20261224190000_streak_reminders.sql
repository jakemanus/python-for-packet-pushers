-- Streak reminders (#20): a push notification at a time the learner picks, if today's goal isn't met yet.
-- Every 15 minutes the database checks whose time has come and, if there's anyone, calls the
-- streak-reminders function, which works out what to say (with the app's own engine) and sends it.

create extension if not exists pg_cron with schema pg_catalog;
create extension if not exists pg_net with schema extensions;

-- One row per device that has reminders on.
create table public.reminders (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users (id) on delete cascade,
  -- Where the browser's maker takes messages for this device. Only the known push services, because
  -- the server sends requests to this address.
  endpoint text not null unique
    check (endpoint ~ '^https://([a-z0-9-]+\.)+(googleapis\.com|google\.com|mozilla\.com|push\.apple\.com|notify\.windows\.com)/' and length(endpoint) < 2000),
  p256dh text not null check (length(p256dh) < 200), -- the device's keys: only it can read what we send
  auth text not null check (length(auth) < 100),
  remind_at time not null check (remind_at <= '23:00'), -- leaves an hour for retries before midnight
  time_zone text not null,
  last_reminded_on date, -- the learner's local day
  created_at timestamptz not null default now()
);
create index reminders_user on public.reminders (user_id);

alter table public.reminders enable row level security;
create policy "read own reminders" on public.reminders for select to authenticated using (user_id = (select auth.uid()));
create policy "turn off own reminders" on public.reminders for delete to authenticated using (user_id = (select auth.uid()));
revoke all on public.reminders from anon, authenticated;
grant select, delete on public.reminders to authenticated;
grant select, update, delete on public.reminders to service_role;

-- Turn on reminders for a device, or change its time. A function rather than an insert, because the
-- device may still be registered to whoever was signed in on it before.
create function public.save_reminder(endpoint text, p256dh text, auth text, remind_at time, time_zone text) returns void
language plpgsql security definer set search_path = '' as $$
#variable_conflict use_column
declare
  uid uuid := auth.uid();
  here timestamp;
begin
  if uid is null then
    raise exception 'not signed in' using errcode = '42501';
  end if;
  if not exists (select 1 from pg_catalog.pg_timezone_names z where z.name = save_reminder.time_zone) then
    raise exception 'unknown time zone' using errcode = '22023';
  end if;
  here := now() at time zone save_reminder.time_zone;

  delete from public.reminders r where r.endpoint = save_reminder.endpoint;
  insert into public.reminders (user_id, endpoint, p256dh, auth, remind_at, time_zone, last_reminded_on)
  values (
    uid, save_reminder.endpoint, save_reminder.p256dh, save_reminder.auth, save_reminder.remind_at, save_reminder.time_zone,
    -- a time that has already passed today starts tomorrow
    case when here::time >= save_reminder.remind_at then here::date end
  );
  -- nobody has more than ten devices; old ones are browsers that never came back
  delete from public.reminders r where r.id in (
    select o.id from public.reminders o where o.user_id = uid order by o.created_at desc offset 10
  );
end;
$$;

-- How the database and the function know each other, and the keys that sign our notifications. The
-- function makes the keys on its first run. Not reachable from the API.
create schema if not exists private;
revoke all on schema private from public;
create table private.reminder_config (
  only_row boolean primary key default true check (only_row),
  function_url text not null,
  secret text not null default gen_random_uuid()::text || gen_random_uuid()::text,
  public_key text,
  private_key jsonb
);
alter table private.reminder_config enable row level security;
-- supabase/seed.sql points a local stack at its own function instead
insert into private.reminder_config (function_url)
  values ('https://uancawjqyolhwozohgox.supabase.co/functions/v1/streak-reminders');

-- The key a browser needs to subscribe; null until the function has run once.
create function public.push_public_key() returns text
language sql stable security definer set search_path = '' as $$ select public_key from private.reminder_config $$;

-- Reminders whose time came within the last hour, on a day they haven't been sent yet.
create function private.reminders_due() returns setof public.reminders
language sql stable security definer set search_path = '' as $$
  select r.* from public.reminders r, lateral (select now() at time zone r.time_zone as here) t
  where t.here::time >= r.remind_at
    and t.here::time < r.remind_at + interval '1 hour'
    and r.last_reminded_on is distinct from t.here::date
$$;

-- The schedule: only wakes the function when there's something to do.
create function public.send_due_reminders() returns void
language plpgsql security definer set search_path = '' as $$
declare
  config private.reminder_config;
begin
  select * into config from private.reminder_config;
  if config.public_key is null or exists (select 1 from private.reminders_due()) then
    perform net.http_post(
      url := config.function_url,
      headers := jsonb_build_object('content-type', 'application/json', 'x-reminder-secret', config.secret),
      timeout_milliseconds := 30000
    );
  end if;
end;
$$;
select cron.schedule('streak-reminders', '*/15 * * * *', 'select public.send_due_reminders()');

-- What the function itself uses, with its server key.
create function public.is_reminder_secret(secret text) returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from private.reminder_config c where c.secret = is_reminder_secret.secret)
$$;
create function public.reminder_keys() returns table (public_key text, private_key jsonb)
language sql stable security definer set search_path = '' as $$
  select c.public_key, c.private_key from private.reminder_config c where c.public_key is not null
$$;
-- Keeps the first keys it is given: every subscription depends on them.
create function public.save_reminder_keys(public_key text, private_key jsonb) returns void
language sql security definer set search_path = '' as $$
  update private.reminder_config c
    set public_key = save_reminder_keys.public_key, private_key = save_reminder_keys.private_key
    where c.public_key is null
$$;
create function public.due_reminders() returns table (id uuid, endpoint text, p256dh text, auth text, time_zone text, events jsonb)
language sql stable security definer set search_path = '' as $$
  select r.id, r.endpoint, r.p256dh, r.auth, r.time_zone,
    coalesce((select jsonb_agg(e.body order by e.at, e.id) from public.events e where e.user_id = r.user_id), '[]')
  from private.reminders_due() r
$$;
create function public.mark_reminded(reminder_id uuid) returns void
language sql security definer set search_path = '' as $$
  update public.reminders r set last_reminded_on = (now() at time zone r.time_zone)::date where r.id = reminder_id
$$;

revoke execute on function
  public.save_reminder(text, text, text, time, text), public.push_public_key(), private.reminders_due(), public.send_due_reminders(),
  public.is_reminder_secret(text), public.reminder_keys(), public.save_reminder_keys(text, jsonb), public.due_reminders(), public.mark_reminded(uuid)
  from public, anon, authenticated;
grant execute on function public.save_reminder(text, text, text, time, text), public.push_public_key() to authenticated;
grant execute on function
  public.send_due_reminders(), public.is_reminder_secret(text), public.reminder_keys(), public.save_reminder_keys(text, jsonb),
  public.due_reminders(), public.mark_reminded(uuid)
  to service_role;
