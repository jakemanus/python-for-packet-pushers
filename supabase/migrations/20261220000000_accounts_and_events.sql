-- Accounts and progress sync (#14, ADR 0002).
-- Progress is an append-only event log, so syncing devices and merging guest progress is a union:
-- each event has an id made on the device, and inserting one twice does nothing.

create table public.profiles (
  id uuid primary key references auth.users (id) on delete cascade,
  created_at timestamptz not null default now()
);

create table public.events (
  user_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
  id text not null,
  at timestamptz not null,
  body jsonb not null, -- the whole event, exactly as the app made it
  synced_at timestamptz not null default now(),
  primary key (user_id, id)
);
create index events_user_at on public.events (user_id, at, id);

-- Row-level security: each user reads and writes only their own rows. No update or delete
-- policies: events are never changed, and deleting an account (#15) cascades from auth.users.
alter table public.profiles enable row level security;
alter table public.events enable row level security;

create policy "read own profile" on public.profiles for select to authenticated using (id = (select auth.uid()));
create policy "read own events" on public.events for select to authenticated using (user_id = (select auth.uid()));
create policy "add own events" on public.events for insert to authenticated with check (user_id = (select auth.uid()));

revoke all on public.profiles, public.events from anon;
grant select on public.profiles to authenticated;
grant select, insert on public.events to authenticated;

-- A profile row for every new account.
create function public.handle_new_user() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  insert into public.profiles (id) values (new.id);
  return new;
end;
$$;
create trigger on_auth_user_created after insert on auth.users
  for each row execute function public.handle_new_user();

-- Free Supabase projects pause after a week without activity; a scheduled workflow calls this.
create function public.keep_alive() returns timestamptz language sql stable as $$ select now() $$;
revoke execute on function public.keep_alive() from public;
grant execute on function public.keep_alive() to anon, authenticated;
