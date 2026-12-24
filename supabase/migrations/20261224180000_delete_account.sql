-- Delete my account (#15). A learner can't touch auth.users directly, so this function does it for
-- them, and only for them: it takes no arguments and acts on whoever is signed in.
-- profiles, events, sessions and linked Google identities all cascade from auth.users.

create function public.delete_account() returns void
language plpgsql security definer set search_path = '' as $$
declare
  uid uuid := auth.uid();
begin
  if uid is null then
    raise exception 'not signed in' using errcode = '42501';
  end if;
  -- the sign-in log has no foreign key to auth.users, and it holds the learner's email address
  delete from auth.audit_log_entries
    where payload ->> 'actor_id' = uid::text or payload -> 'traits' ->> 'user_id' = uid::text;
  delete from auth.users where id = uid;
end;
$$;
revoke execute on function public.delete_account() from public, anon;
grant execute on function public.delete_account() to authenticated;
