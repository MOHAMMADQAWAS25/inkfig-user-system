-- New and existing accounts retain access until an administrator intervenes.
alter table public.user_accounts
    add column if not exists publishing_blocked boolean not null default false,
    add column if not exists participation_blocked boolean not null default false,
    add column if not exists publishing_updated_by uuid references public.user_accounts(user_id) on delete set null,
    add column if not exists publishing_updated_at timestamptz,
    add column if not exists participation_updated_by uuid references public.user_accounts(user_id) on delete set null,
    add column if not exists participation_updated_at timestamptz;
