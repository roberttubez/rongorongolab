-- The site reads its versioned catalog directly. Preserve existing rows and
-- the original migration, but retire this project's scheduled outbound fetch.
do $migration$
declare
  job_id bigint;
  routine regprocedure;
begin
  for job_id in
    select jobid from cron.job
    where jobname = 'sync-rongorongo-publications' and database = current_database()
  loop
    perform cron.unschedule(job_id);
  end loop;

  -- Scope to actual http extension members, including overloads, without
  -- changing grants on unrelated functions in the extensions schema.
  for routine in
    select p.oid::regprocedure
    from pg_proc p
    join pg_depend d on d.classid = 'pg_proc'::regclass and d.objid = p.oid
    join pg_extension e on d.refclassid = 'pg_extension'::regclass and d.refobjid = e.oid
    where d.deptype = 'e' and e.extname = 'http' and p.prokind = 'f'
  loop
    execute format('revoke execute on function %s from public, anon, authenticated', routine);
    if has_function_privilege('anon', routine, 'EXECUTE')
       or has_function_privilege('authenticated', routine, 'EXECUTE') then
      raise exception 'Unexpected inherited HTTP permission on %', routine;
    end if;
  end loop;
end;
$migration$;

revoke all on public.research_publications from public, anon, authenticated;
drop function if exists lab_private.sync_publications();
