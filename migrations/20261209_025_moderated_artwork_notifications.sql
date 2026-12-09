alter table public.notifications
    add column work_title_snapshot varchar(160),
    drop constraint notifications_event_type_check,
    add constraint notifications_event_type_check check (event_type in (
        'follow', 'like', 'save', 'submission_approved', 'submission_rejected',
        'withdrawal_approved', 'withdrawal_rejected', 'work_deleted'
    ));
