-- The static viewer replaced the only consumer of the http extension in this project.
-- Revoke access to the mirror while keeping its data and the shared cron infrastructure.
-- On hosted Supabase, postgres cannot revoke supabase_admin's PUBLIC function grants.
-- Disable this now-unused extension with RESTRICT. Any other dependencies abort the change.
do $retire$
declare
  job_id bigint;
begin
  perform pg_advisory_xact_lock(hashtext('rongorongolab.publications'));
  for job_id in
    select jobid from cron.job
    where jobname = 'sync-rongorongo-publications' and database = current_database()
  loop
    perform cron.unschedule(job_id);
  end loop;

  if exists (select 1 from cron.job where database = current_database()
             and command ~* '(sync_publications|extensions[.]http|http_(get|head|post|put|patch|delete))') then
    raise exception 'Another scheduled task may still need the HTTP extension';
  end if;
end;
$retire$;

revoke all on public.research_publications from public, anon, authenticated;
drop policy if exists "Read the public catalog" on public.research_publications;
drop function if exists lab_private.sync_publications() restrict;
drop extension if exists http restrict;

do $verify$
begin
  if exists (select 1 from pg_extension where extname = 'http')
     or exists (select 1 from cron.job where jobname = 'sync-rongorongo-publications' and database = current_database())
     or to_regprocedure('lab_private.sync_publications()') is not null
     or has_table_privilege('anon', 'public.research_publications', 'SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER')
     or has_table_privilege('authenticated', 'public.research_publications', 'SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER') then
    raise exception 'Publication mirror retirement incomplete';
  end if;
end;
$verify$;
