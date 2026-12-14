insert into public.permissions (code, description)
values ('users.profile.edit', 'Read and edit managed user profile details')
on conflict (code) do nothing;

insert into public.role_permissions (role_code, permission_code) values
    ('admin', 'users.profile.edit'),
    ('system_administrator', 'users.profile.edit')
on conflict (role_code, permission_code) do nothing;
