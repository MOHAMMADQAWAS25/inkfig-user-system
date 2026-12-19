-- Preserve existing access on first installation only. A rerun must respect revocations.
with added as (
    insert into public.permissions(code, description)
    values ('suggestions.manage', 'Manage shared search suggestions')
    on conflict (code) do nothing
    returning code
)
insert into public.role_permissions(role_code, permission_code)
select r.code, p.code from public.roles r cross join added p
where r.code in ('admin', 'system_administrator')
on conflict do nothing;
