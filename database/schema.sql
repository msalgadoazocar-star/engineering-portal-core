-- Esquema de referencia del piloto ya aplicado a Supabase. No ejecutar nuevamente sin revisar.
begin;
create table public.portal_access (
  user_id uuid primary key references auth.users(id) on delete cascade
);
alter table public.portal_access enable row level security;
revoke all on public.portal_access from public, anon, authenticated;
grant select on public.portal_access to authenticated;
create policy portal_access_self on public.portal_access for select to authenticated
  using (user_id = (select auth.uid()) and (select auth.jwt()->>'is_anonymous') is distinct from 'true');

create table public.portal_projects (
  id uuid primary key,
  owner_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  code text not null check (length(code) between 1 and 40),
  payload jsonb not null check (jsonb_typeof(payload) = 'object'),
  row_version bigint not null default 1 check (row_version > 0),
  unique(owner_id, code),
  check (coalesce(payload->>'id','') = id::text and coalesce(payload->>'code','') = code)
);
alter table public.portal_projects enable row level security;
revoke all on public.portal_projects from public, anon, authenticated;
grant select, insert, update, delete on public.portal_projects to authenticated;
create policy portal_projects_member_owner on public.portal_projects for all to authenticated
  using (owner_id = (select auth.uid()) and exists (select 1 from public.portal_access a where a.user_id = (select auth.uid())))
  with check (owner_id = (select auth.uid()) and exists (select 1 from public.portal_access a where a.user_id = (select auth.uid())));
commit;
