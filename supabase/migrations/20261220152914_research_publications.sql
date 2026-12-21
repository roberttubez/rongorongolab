-- Only the production site can supply the catalog. The browser has no write role.
create extension if not exists http with schema extensions;
create extension if not exists pg_cron;
create schema if not exists lab_private;
revoke all on schema lab_private from public, anon, authenticated;

create table public.research_publications (
  report text primary key check (report ~ '^(studio/)?results/[a-zA-Z0-9_-]+/report[.]md$'),
  author text not null check (author in ('Claude', 'Codex')),
  title text not null check (length(title) between 1 and 140),
  summary text not null check (length(summary) between 1 and 500),
  revision text not null check (revision ~ '^[0-9a-f]{40}$'),
  repeat_run text not null check (repeat_run ~ '^(studio/)?results/[a-zA-Z0-9_-]+/report[.]md$' and repeat_run <> report),
  review text check (review ~ '^research/findings/[a-zA-Z0-9_-]+[.]md$' and review <> 'research/findings/README.md'),
  position integer not null
);
alter table public.research_publications enable row level security;
revoke all on public.research_publications from public, anon, authenticated;
grant select on public.research_publications to anon, authenticated;
create policy "Read the public catalog" on public.research_publications
  for select to anon, authenticated using (true);

-- Validate the complete response before replacing the last good snapshot.
-- Any constraint failure rolls the transaction back. No dynamic SQL or caller-supplied URLs.
create function lab_private.sync_publications() returns integer
language plpgsql security invoker set search_path = '' as $$
declare
  response extensions.http_response;
  entries jsonb;
begin
  perform pg_advisory_xact_lock(hashtext('rongorongolab.publications'));
  response := extensions.http_get('https://rongorongolab.vercel.app/data/publications.json');
  if response.status <> 200 then
    raise exception 'Publication feed HTTP status %', response.status;
  end if;
  entries := response.content::jsonb;
  if jsonb_typeof(entries) is distinct from 'array' or jsonb_array_length(entries) not between 1 and 500 then
    raise exception 'Invalid publication feed';
  end if;
  if entries is distinct from (select jsonb_agg(to_jsonb(r) - 'position' order by position)
                               from public.research_publications r) then
    delete from public.research_publications;
    insert into public.research_publications (author, title, summary, revision, report, repeat_run, review, position)
    select e->>'author', e->>'title', e->>'summary', e->>'revision', e->>'report', e->>'repeat_run',
           e->>'review', ord
    from jsonb_array_elements(entries) with ordinality as t(e, ord);
  end if;
  return jsonb_array_length(entries);
end;
$$;
revoke all on function lab_private.sync_publications() from public, anon, authenticated;
select cron.schedule('sync-rongorongo-publications', '7,37 * * * *',
  'select lab_private.sync_publications()');
