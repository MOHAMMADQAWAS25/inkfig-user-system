-- Additive. Existing timestamps remain unchanged. Absence of evidence is not email proof.
insert into public.permissions (code, description)
values ('users.verify', 'Verify a pending signup after independent proof of email ownership')
on conflict (code) do nothing;

insert into public.role_permissions (role_code, permission_code)
values ('system_administrator', 'users.verify')
on conflict (role_code, permission_code) do nothing;

create table inkfig_internal.manual_email_verifications (
    user_id uuid primary key references public.user_accounts(user_id) on delete cascade,
    verified_by uuid not null references public.user_accounts(user_id),
    verified_at timestamptz not null,
    reason text not null check (length(btrim(reason)) between 3 and 255),
    check (user_id <> verified_by)
);
revoke all on inkfig_internal.manual_email_verifications from public, anon, authenticated;
alter table inkfig_internal.manual_email_verifications enable row level security;
create index manual_email_verifications_actor_idx
    on inkfig_internal.manual_email_verifications (verified_by);
