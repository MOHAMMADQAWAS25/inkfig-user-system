alter table public.email_code_rate_limits
    add column recent_send_times timestamptz[] not null default '{}';
