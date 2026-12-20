-- Preserve deleted custom role names for earlier permission and assignment history.
set local lock_timeout = '3s';
alter table inkfig_internal.role_changes
    add column deleted_role_name text,
    drop constraint role_changes_action_check,
    add constraint role_changes_action_check check (action in ('created','permissions','assigned','deleted')),
    add constraint role_changes_deletion_check check (
        (action='deleted') = (deleted_role_name is not null)
        and (action<>'deleted' or role_code ~ '^custom_[0-9a-f]{32}$')
    );
create unique index role_changes_one_deletion on inkfig_internal.role_changes(role_code)
    where action='deleted';
