-- Shared by the identity and artwork APIs. Run in the migration runner transaction.
set local lock_timeout='5s';
lock table public.content_reports in share row exclusive mode;

create table inkfig_internal.report_action_history (
    event_id bigint generated always as identity primary key,
    report_id uuid not null references public.content_reports(report_id),
    action text not null check (action in ('legacy_review','legacy_action','dismissed',
       'post_deleted','exhibition_removed','suspended','related','unavailable')),
    actor_id uuid,
    reason text,
    duration_hours integer check (duration_hours in (1,24,168,720)),
    exhibition_id uuid,
    source_report_id uuid references public.content_reports(report_id),
    occurred_at timestamptz not null default clock_timestamp(),
    unique (report_id,action)
);
alter table inkfig_internal.report_action_history enable row level security;
revoke all on inkfig_internal.report_action_history from public, anon, authenticated;
create index report_action_filter on inkfig_internal.report_action_history(action,report_id);
create index report_action_source on inkfig_internal.report_action_history(source_report_id)
    where source_report_id is not null;

alter table public.content_reports add column work_title_snapshot text;
update public.content_reports r set work_title_snapshot=coalesce(
    (select title from public.works where work_id=r.target_work_id),
    (select title from public.work_deletion_audits where work_id=r.target_work_id order by deleted_at desc limit 1))
where r.target_type='work';

-- Retain the last recorded reviewer and timestamp. Do not infer a suspension from account state.
insert into inkfig_internal.report_action_history(report_id,action,actor_id,reason,occurred_at)
select r.report_id, case when r.status='reviewed' then 'legacy_review'
    when r.status='dismissed' then 'dismissed'
    when d.work_id is not null then 'post_deleted' else 'legacy_action' end,
    r.reviewer_user_id, coalesce(d.reason,r.reviewer_notes), coalesce(r.reviewed_at,r.created_at)
from public.content_reports r
left join lateral (
    select work_id,reason from public.work_deletion_audits
    where r.status='actioned' and work_id=r.target_work_id and deleted_by_user_id=r.reviewer_user_id
    order by deleted_at desc limit 1
) d on true
where r.status<>'pending';

update public.content_reports set status='pending',reviewer_user_id=null,reviewed_at=null,reviewer_notes=null
where status='reviewed';
alter table public.content_reports drop constraint content_reports_status_check,
    add constraint content_reports_status_check check(status in ('pending','dismissed','actioned'));

drop index public.content_reports_unique_user_report_idx;
drop index public.content_reports_unique_work_report_idx;
create unique index content_reports_unique_user_report_idx on public.content_reports(reporter_user_id,target_user_id)
    where target_type='user' and status='pending';
create unique index content_reports_unique_work_report_idx on public.content_reports(reporter_user_id,target_work_id)
    where target_type='work' and status='pending';
create index report_user_cooldown on public.content_reports(reporter_user_id,target_user_id,reviewed_at desc)
    where target_type='user' and status<>'pending';
create index report_work_cooldown on public.content_reports(reporter_user_id,target_work_id,reviewed_at desc)
    where target_type='work' and status<>'pending';

-- Resolve missing targets without crediting a human with an action they never performed.
with closed as (
    update public.content_reports r set status='actioned',reviewed_at=now()
    where status='pending' and target_type='work' and not exists (
        select 1 from public.works w where w.work_id=r.target_work_id and w.status='published'
        and (exists(select 1 from inkfig_internal.regular_work_ids g where g.work_id=w.work_id)
             or exists(select 1 from public.exhibition_submissions s where s.work_id=w.work_id and s.status='approved')))
    returning report_id
)
insert into inkfig_internal.report_action_history(report_id,action)
select report_id,'unavailable' from closed;

-- Lock once per decision. A failed downstream operation rolls this change back with its transaction.
create function inkfig_internal.take_report_action(
    rid uuid, actor uuid, kind text, why text, hours integer default null, exhibition uuid default null
) returns uuid language plpgsql as $$
declare r public.content_reports%rowtype;
begin
    select * into r from public.content_reports where report_id=rid for update;
    if not found or actor is null or kind is null or r.status='dismissed' or kind not in ('dismissed','suspended','post_deleted','exhibition_removed')
       or (kind='dismissed' and r.status<>'pending')
       or (kind in ('post_deleted','exhibition_removed') and r.target_type<>'work')
       or exists(select 1 from inkfig_internal.report_action_history h where h.report_id=rid
                 and (h.action in (kind,'related','unavailable','legacy_action')
                      or (kind in ('post_deleted','exhibition_removed')
                          and h.action in ('post_deleted','exhibition_removed'))))
    then return null; end if;
    insert into inkfig_internal.report_action_history(report_id,action,actor_id,reason,duration_hours,exhibition_id)
    values(rid,kind,actor,why,hours,exhibition);
    update public.content_reports set status=case when kind='dismissed' then 'dismissed' else 'actioned' end,
        reviewer_user_id=actor,reviewed_at=clock_timestamp(),reviewer_notes=why where report_id=rid;
    if kind in ('post_deleted','exhibition_removed') then
        perform set_config('inkfig.report_source',rid::text,true);
    end if;
    return case when kind='dismissed' then rid when kind='suspended' then r.target_user_id else r.target_work_id end;
end $$;

-- Also covers direct owner/moderator deletion and approved exhibition withdrawals.
create function inkfig_internal.close_missing_work_reports() returns trigger language plpgsql as $$
declare source_id uuid;
begin
    if not exists(select 1 from public.content_reports where target_work_id=old.work_id and status='pending')
    then return null; end if;
    if tg_table_name='exhibition_submissions' and exists(
        select 1 from public.exhibition_submissions s where s.work_id=old.work_id and s.status='approved'
    ) then return null; end if;
    select h.report_id into source_id from inkfig_internal.report_action_history h
    join public.content_reports r using(report_id) where r.target_work_id=old.work_id
    and h.action in ('post_deleted','exhibition_removed') and h.report_id=nullif(current_setting('inkfig.report_source',true),'')::uuid
    order by h.event_id desc limit 1;
    with closed as (
        update public.content_reports set status='actioned',reviewed_at=clock_timestamp()
        where target_work_id=old.work_id and status='pending' returning report_id
    )
    insert into inkfig_internal.report_action_history(report_id,action,source_report_id)
    select report_id,case when source_id is null then 'unavailable' else 'related' end,source_id from closed;
    return null;
end $$;
create trigger reports_after_work_delete after delete on public.works
    for each row execute function inkfig_internal.close_missing_work_reports();
create trigger reports_after_exhibition_removal after update of status on public.exhibition_submissions
    for each row when (old.status='approved' and new.status<>'approved')
    execute function inkfig_internal.close_missing_work_reports();
revoke all on function inkfig_internal.take_report_action(uuid,uuid,text,text,integer,uuid) from public;
revoke all on function inkfig_internal.close_missing_work_reports() from public;
