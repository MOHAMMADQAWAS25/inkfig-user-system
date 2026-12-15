-- A false participation flag means unrestricted. Existing true flags are participation-only.
alter table public.user_accounts
  add column participation_full boolean not null default false,
  add column participation_reason varchar(255),
  add constraint participation_level check (not participation_full or participation_blocked);

create table inkfig_internal.restriction_history (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null, actor_id uuid not null, exhibition_id uuid,
  scope text not null check (scope in ('account','publishing','reporting','participation','single')),
  previous_level text not null, new_level text not null,
  reason text, created_at timestamptz not null default clock_timestamp(),
  duration_hours integer check(duration_hours in (1,24,168,720)),
  expires_at timestamptz, current_block boolean not null default false,
  automatic boolean not null default false, attempted_at timestamptz,
  email_sent_at timestamptz,
  check(new_level <> 'none' or duration_hours is null),
  check (actor_id <> user_id and (previous_level <> new_level or new_level <> 'none')),
  check ((scope='single') = (exhibition_id is not null)),
  check (new_level in ('none','full','participation','blocked')),
  check (new_level='none' or (reason is not null and length(trim(reason)) between 3 and 255))
);
create index restriction_history_target on inkfig_internal.restriction_history(user_id,created_at desc);
revoke all on inkfig_internal.restriction_history from public,anon,authenticated;
create unique index one_current_restriction on inkfig_internal.restriction_history(user_id,scope,exhibition_id)
  nulls not distinct where current_block;
create index due_restrictions on inkfig_internal.restriction_history(expires_at)
  where current_block and expires_at is not null;
create index pending_account_mail on inkfig_internal.restriction_history(created_at)
  where scope='account' and email_sent_at is null;
grant select,insert,update(email_sent_at,attempted_at,current_block) on inkfig_internal.restriction_history to service_role;

alter table public.notifications drop constraint notifications_event_type_check,
  add column restriction jsonb,
  add constraint notifications_event_type_check check (event_type in (
    'follow','like','save','submission_approved','submission_rejected','withdrawal_approved',
    'withdrawal_rejected','work_deleted','submission_removed','restriction'
  ));

-- Serialize changes on the target account. Old timers retire atomically.
create function inkfig_internal.start_restriction() returns trigger language plpgsql
set search_path=pg_catalog,public as $$
begin
  update inkfig_internal.restriction_history set current_block=false
    where user_id=new.user_id and scope=new.scope and exhibition_id is not distinct from new.exhibition_id
      and current_block;
  new.current_block := new.new_level <> 'none';
  new.expires_at := new.created_at + make_interval(hours=>new.duration_hours);
  return new;
end $$;
create trigger restriction_deadline before insert on inkfig_internal.restriction_history
  for each row execute function inkfig_internal.start_restriction();

-- NULL means permanent for a set flag, including legacy blocks.
create function inkfig_internal.block_until(target uuid, kind text, event_id uuid default null)
returns timestamptz language sql stable set search_path=pg_catalog,public as $$
  select expires_at from inkfig_internal.restriction_history
  where user_id=target and scope=kind and exhibition_id is not distinct from event_id and current_block
$$;
revoke all on function inkfig_internal.block_until(uuid,text,uuid) from public,anon,authenticated;
grant execute on function inkfig_internal.block_until(uuid,text,uuid) to service_role;

-- One durable notification per real state transition, in the same transaction.
create function inkfig_internal.notify_restriction() returns trigger language plpgsql
set search_path = pg_catalog, public as $$
declare remaining text;
begin
  if new.scope='single' then
    select case when participation_full then 'full' when participation_blocked then 'participation' end
      into remaining from public.user_accounts where user_id=new.user_id
      and coalesce(inkfig_internal.block_until(new.user_id,'participation'),'infinity')>statement_timestamp();
  elsif new.scope='participation' and exists (
    select 1 from public.exhibition_blocks where user_id=new.user_id
      and coalesce(inkfig_internal.block_until(new.user_id,'single',exhibition_id),'infinity')>statement_timestamp()
  ) then remaining := 'single';
  end if;
  insert into public.notifications(recipient_user_id,actor_user_id,event_type,exhibition_id,
    exhibition_name,decision_reason,decision_key,restriction)
  values(new.user_id,new.actor_id,'restriction',new.exhibition_id,
    (select name from public.exhibitions where exhibition_id=new.exhibition_id),
    new.reason,new.id::text,jsonb_build_object('scope',new.scope,'level',new.new_level,'remaining',remaining,
      'expires_at',new.expires_at,'duration_hours',new.duration_hours::text,'automatic',new.automatic::text));
  return new;
end $$;
create trigger on_restriction after insert on inkfig_internal.restriction_history
  for each row execute function inkfig_internal.notify_restriction();