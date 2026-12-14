-- Administrators review reports, but cannot submit them.
delete from public.role_permissions
where permission_code = 'reports.create'
  and role_code in ('admin', 'system_administrator');
