-- Existing supervisors review submissions. Only administrators currently organize events.
insert into public.permissions(code,description) values
 ('exhibitions.organize','Create exhibitions and edit exhibition details, banners and logos'),
 ('exhibitions.delete','Delete exhibitions and their uploaded works')
on conflict (code) do nothing;
update public.permissions set description='Review submissions and withdrawals and manage single-exhibition blocks'
where code='exhibitions.manage';
insert into public.role_permissions(role_code,permission_code)
select role_code, p.code from public.role_permissions
cross join (values ('exhibitions.organize'),('exhibitions.delete')) p(code)
where role_code in ('admin','system_administrator') and permission_code='exhibitions.manage'
on conflict do nothing;

create unique index if not exists roles_normalized_name on public.roles(lower(btrim(name)));
create table if not exists inkfig_internal.role_changes (
    id bigint generated always as identity primary key,
    actor_id uuid not null,
    role_code text not null,
    action text not null check(action in ('created','permissions','assigned')),
    added text[] not null default '{}',
    removed text[] not null default '{}',
    target_id uuid,
    previous_role text,
    affected_users integer not null,
    created_at timestamptz not null default now()
);
alter table inkfig_internal.role_changes enable row level security;
revoke all on inkfig_internal.role_changes from public, anon, authenticated;
create index if not exists role_changes_by_role on inkfig_internal.role_changes(role_code,id desc);
