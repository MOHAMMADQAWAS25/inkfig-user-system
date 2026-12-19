import logging
from src.entities.dto.administration import ReportingRestriction as ReportingRestriction
from src.infrastructure.repositories.restriction_events import deliver_restriction, record_restriction, same_duration
from datetime import datetime
from typing import Annotated, Literal, NoReturn
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.db.postgres.session import get_database_session
from src.infrastructure.config.settings import get_settings
from src.infrastructure.integrations.avatar_storage import avatar_storage_for
from src.infrastructure.integrations.notification_realtime import (
    publish_reports_changed,
)
from src.entities.enums.role import Role, can_manage_role
from src.interface.dependencies.authorization import Principal, require_permission
from src.app.services.administration_service import AdministrationService
from src.entities.dto.administration import ChangeStatusRequest
from src.interface.api.routes.administration import change_status, service as administration_service

router = APIRouter(prefix="/reports", tags=["reports"])
ReasonCode = Literal["harassment", "hate_speech", "explicit_content", "violence", "spam", "copyright", "impersonation", "other"]
ReportStatus = Literal["pending", "dismissed", "actioned"]


class CreateReportRequest(BaseModel):
    target_type: Literal["work", "user"]
    target_user_id: UUID
    target_work_id: UUID | None = None
    reason_code: ReasonCode
    details: str | None = Field(default=None, max_length=255)

    @model_validator(mode="after")
    def validate_target_and_details(self) -> "CreateReportRequest":
        if (self.target_type == "work") != (self.target_work_id is not None):
            raise ValueError("A work report requires a work identifier.")
        if self.target_type == "user" and self.reason_code not in {
            "impersonation", "harassment", "spam", "hate_speech", "other"
        }:
            raise ValueError("This reason is only available for work reports.")
        if self.details is not None:
            self.details = " ".join(self.details.split()) or None
        if self.reason_code == "other" and len(self.details or "") < 3:
            raise ValueError("Other reports require 3 to 255 characters of additional details.")
        return self


class ReviewReportRequest(BaseModel):
    status: Literal["dismissed"]
    notes: str | None = Field(default=None, max_length=2000)


class ReportAction(BaseModel):
    action: str
    actor_name: str | None
    reason: str | None
    duration_hours: int | None
    occurred_at: datetime
    source_report_id: UUID | None
    exhibition_name: str | None


class ReportExhibition(BaseModel):
    exhibition_id: UUID
    name: str


class ReportItem(BaseModel):
    history: list[ReportAction] = Field(default_factory=list)
    exhibitions: list[ReportExhibition] = Field(default_factory=list)
    regular_work: bool = False
    report_id: UUID
    reporter_user_id: UUID
    reporter_name: str
    reporter_avatar_url: str | None = None
    reporter_reporting_blocked: bool = False
    reporter_can_be_restricted: bool = False
    target_type: str
    target_user_id: UUID
    target_user_name: str
    target_work_id: UUID | None
    target_work_title: str | None
    target_work_available: bool = False
    target_work_published: bool = False
    target_user_active: bool = True
    reason_code: str
    details: str | None
    status: str
    reviewer_notes: str | None
    created_at: datetime
    reviewed_at: datetime | None


class ReportPage(BaseModel):
    items: list[ReportItem]
    next_cursor: int | None = None
    total: int = 0
    type_counts: dict[str, int] = Field(default_factory=dict)
    queue_counts: dict[str, int] = Field(default_factory=dict)


class PendingReportCount(BaseModel):
    pending_count: int
    user: int
    work: int


class ReportingEligibility(BaseModel):
    allowed: bool


async def _reporting_blocked(session: AsyncSession, user_id: UUID, *, lock: bool = False) -> bool:
    # Recheck the current grant on the existing account read. A user can be
    # promoted while a previously issued user or supervisor token is valid.
    query = """
        select ua.reporting_blocked and
          coalesce(inkfig_internal.block_until(ua.user_id,'reporting'),'infinity')>statement_timestamp()
        from user_accounts ua
        join user_roles ur on ur.user_id = ua.user_id
        join role_permissions rp on rp.role_code = ur.role_code
        where ua.user_id = :user_id and ua.account_status = 'active'
          and rp.permission_code = 'reports.create'
    """
    if lock:
        query += " for update of ua, ur"
    blocked = await session.scalar(text(query), {"user_id": user_id})
    if blocked is None:
        raise HTTPException(403, "You do not have permission to perform this action.")
    return bool(blocked)


@router.get("/eligibility", response_model=ReportingEligibility)
async def reporting_eligibility(
    principal: Annotated[Principal, Depends(require_permission("reports.create"))],
    session: Annotated[AsyncSession, Depends(get_database_session)],
) -> ReportingEligibility:
    blocked = await _reporting_blocked(session, principal.user_id)
    return ReportingEligibility(allowed=not blocked)


@router.put("/reporters/{user_id}/restriction", status_code=204)
async def restrict_reporter(
    user_id: UUID,
    request: ReportingRestriction,
    principal: Annotated[Principal, Depends(require_permission("reports.manage"))],
    session: Annotated[AsyncSession, Depends(get_database_session)],
) -> Response:
    if user_id == principal.user_id:
        raise HTTPException(403, "You cannot restrict your own reporting access.")
    row = (await session.execute(text("""
        select ua.user_id,ua.reporting_blocked, ur.role_code,
               exists(select 1 from role_permissions rp where rp.role_code=ur.role_code
                      and rp.permission_code='reports.create') can_report
        from user_accounts ua
        join user_roles ur on ur.user_id=ua.user_id
        where ua.user_id=:user_id for share of ur for update of ua
    """), {"user_id": user_id})).mappings().first()
    if row is None:
        raise HTTPException(404, "Account not found.")
    if (not row["role_code"] or not can_manage_role(principal.role, Role(row["role_code"]))
            or (request.blocked and not row["can_report"])):
        raise HTTPException(403, "You cannot manage this account's reporting access.")
    if row["reporting_blocked"] == request.blocked and (not request.blocked or await same_duration(session, user_id, "reporting", request.duration_hours)):
        return Response(status_code=204)
    event = await record_restriction(session, user_id, principal.user_id, "reporting",
        "blocked" if row["reporting_blocked"] else "none", "blocked" if request.blocked else "none", request.reason, request.duration_hours)
    await session.execute(text("""
        update user_accounts set reporting_blocked=:blocked,
        reporting_restriction_updated_by=:actor, reporting_restriction_updated_at=now(), updated_at=now()
        where user_id=:user_id
    """), {"blocked": request.blocked, "actor": principal.user_id, "user_id": user_id})
    await session.commit()
    await deliver_restriction(session, user_id, "reporting", event)
    await notify_report_managers(session)
    return Response(status_code=204)


@router.get("/pending-count", response_model=PendingReportCount)
async def pending_report_count(
    _: Annotated[Principal, Depends(require_permission("reports.manage"))],
    session: Annotated[AsyncSession, Depends(get_database_session)],
) -> PendingReportCount:
    counts = await session.scalar(text("""
        select jsonb_build_object('user', count(*) filter(where target_type='user'),
                                  'work', count(*) filter(where target_type='work'))
        from content_reports where status='pending'
    """))
    return PendingReportCount(pending_count=counts["user"] + counts["work"], **counts)


async def notify_report_managers(session: AsyncSession) -> None:
    """The report mutation is already committed; delivery must not undo it."""
    try:
        await publish_reports_changed(session)
    except Exception:
        await session.rollback()
        logging.getLogger(__name__).exception("Report live delivery failed; report state remains saved")


@router.post("", status_code=204)
async def create_report(request: CreateReportRequest, principal: Annotated[Principal, Depends(require_permission("reports.create"))], session: Annotated[AsyncSession, Depends(get_database_session)]) -> Response:
    # Serialize against admin restrictions so an already-blocked user cannot race a submission.
    blocked = await _reporting_blocked(session, principal.user_id, lock=True)
    if blocked:
        raise HTTPException(403, "Your reporting privileges have been blocked by an administrator.")
    if request.target_user_id == principal.user_id:
        raise HTTPException(409, "You cannot report yourself or your own work.")
    target_exists = await session.scalar(text("select exists(select 1 from user_accounts where user_id=:user_id and account_status='active' and email_verified_at is not null)"), {"user_id": request.target_user_id})
    if not target_exists:
        raise HTTPException(404, "The reported account is unavailable.")
    if request.target_type == "work":
        # Serialize report creation against deletion and exhibition removal.
        await session.execute(text("select work_id from works where work_id=:id for share"),
                              {"id": request.target_work_id})
        await session.execute(text("""select submission_id from exhibition_submissions
            where work_id=:id and status='approved' order by submission_id for share"""),
                              {"id": request.target_work_id})
        work_exists = await session.scalar(text("select exists(select 1 from inkfig_internal.visible_works where work_id=:work_id and owner_user_id=:owner_id and status='published')"), {"work_id": request.target_work_id, "owner_id": request.target_user_id})
        if not work_exists:
            raise HTTPException(404, "The reported work is unavailable.")
    try:
        created = await session.execute(text("""
            insert into content_reports(reporter_user_id,target_type,target_user_id,target_work_id,
                                        reason_code,details,work_title_snapshot)
            select :reporter,:target_type,:target_user,:target_work,:reason,:details,
                (select title from works where work_id=cast(:target_work as uuid))
            where not exists (
                select 1 from content_reports where reporter_user_id=:reporter
                and status<>'pending' and reviewed_at>clock_timestamp()-interval '24 hours'
                and target_type=:target_type and
                ((target_type='work' and target_work_id=:target_work)
                  or (target_type='user' and target_user_id=:target_user))
            ) returning report_id
        """), {"reporter": principal.user_id, "target_type": request.target_type,
               "target_user": request.target_user_id, "target_work": request.target_work_id,
               "reason": request.reason_code, "details": request.details})
        if created.first() is None:
            raise HTTPException(429, "Wait 24 hours after resolution before reporting this subject again.")
        await session.commit()
        await notify_report_managers(session)
    except IntegrityError as error:
        await session.rollback()
        if getattr(error.orig, "sqlstate", None) != "23505":
            raise
        raise HTTPException(409, "You have already reported this subject.") from error
    return Response(status_code=204)


@router.get("", response_model=ReportPage)
async def list_reports(
    principal: Annotated[Principal, Depends(require_permission("reports.manage"))],
    session: Annotated[AsyncSession, Depends(get_database_session)],
    status: str | None = Query(default=None, pattern="^(pending|dismissed|actioned|history)$"),
    limit: int = Query(25, ge=1, le=100), cursor: int = Query(0, ge=0, le=100_000),
    target_type: Literal["work", "user"] | None = None,
    reason_code: str | None = Query(default=None, pattern="^(harassment|hate_speech|sexual_content|explicit_content|violence|spam|copyright|impersonation|other)$"),
    sort: Literal["newest", "oldest"] = "newest",
    action: Literal["dismissed", "post_deleted", "exhibition_removed", "suspended", "related", "unavailable", "legacy_action", "legacy_review"] | None = None,
) -> ReportPage:
    scope = {"status": status, "reason": reason_code, "action": action}
    parameters = {**scope, "target_type": target_type, "limit": limit + 1, "cursor": cursor}
    match = """
        (cast(:status as text) is null or r.status=cast(:status as text)
         or (cast(:status as text)='history' and r.status<>'pending'))
        and (cast(:reason as text) is null or r.reason_code=cast(:reason as text))
        and (cast(:action as text) is null or exists (
             select 1 from inkfig_internal.report_action_history h
             where h.report_id=r.report_id and h.action=:action))
    """
    counts = (await session.execute(text(f"""
        select count(*) filter(where matches) as all_count,
            count(*) filter(where matches and target_type='work') as work_count,
            count(*) filter(where matches and target_type='user') as user_count,
            count(*) filter(where status='pending' and target_type='user') as pending_user,
            count(*) filter(where status='pending' and target_type='work') as pending_work,
            count(*) filter(where status<>'pending') as history_count
        from (select target_type,status,({match}) as matches from content_reports r) scoped
    """), scope)).mappings().one()
    type_counts = {"all": int(counts["all_count"]), "work": int(counts["work_count"]), "user": int(counts["user_count"])}
    queues = {"work": int(counts["pending_work"]), "user": int(counts["pending_user"]), "history": int(counts["history_count"])}
    order = "r.reviewed_at" if status in ("history", "dismissed", "actioned") else "r.created_at"
    direction = "asc" if sort == "oldest" else "desc"
    rows = (await session.execute(text(f"""
        select r.*, coalesce(reporter.full_name,'Unknown account') reporter_name,
               reporter.avatar_object_path reporter_avatar_path,
               coalesce(reporter_account.reporting_blocked,false) and
               coalesce(inkfig_internal.block_until(reporter_account.user_id,'reporting'),'infinity')>statement_timestamp() reporter_reporting_blocked,
               reporter_role.role_code as reporter_role,
               exists(select 1 from role_permissions rp where rp.role_code=reporter_role.role_code
                      and rp.permission_code='reports.create') as can_report,
               coalesce(target.full_name,'Removed account') target_user_name, coalesce(w.title,r.work_title_snapshot) target_work_title,
                exists(select 1 from inkfig_internal.regular_work_ids g where g.work_id=w.work_id and w.status='published') regular_work,
                coalesce((select jsonb_agg(jsonb_build_object('exhibition_id',s.exhibition_id,'name',e.name)
                                    order by e.event_at desc,s.exhibition_id)
                          from exhibition_submissions s join exhibitions e using(exhibition_id)
                          where s.work_id=w.work_id and s.status='approved' and s.user_id=r.target_user_id
                          and e.event_at<=statement_timestamp()),'[]'::jsonb) exhibitions,
                coalesce((select jsonb_agg(jsonb_build_object(
                    'action',h.action,'actor_name',p.full_name,'reason',h.reason,
                    'duration_hours',h.duration_hours,'occurred_at',h.occurred_at,
                    'source_report_id',h.source_report_id,'exhibition_name',e.name)
                    order by h.occurred_at,h.event_id)
                    from inkfig_internal.report_action_history h
                    left join user_profiles p on p.user_id=h.actor_id
                    left join exhibitions e on e.exhibition_id=h.exhibition_id
                    where h.report_id=r.report_id),'[]'::jsonb) history,
               coalesce(visible.work_id is not null and work_owner.account_status='active',false) target_work_available,
               coalesce(w.status='published',false) target_work_published,
               coalesce(target_account.account_status='active',false) target_user_active
        from content_reports r
        left join user_profiles reporter on reporter.user_id=r.reporter_user_id
        left join user_accounts reporter_account on reporter_account.user_id=r.reporter_user_id
        left join user_roles reporter_role on reporter_role.user_id=r.reporter_user_id
        left join user_profiles target on target.user_id=r.target_user_id
        left join user_accounts target_account on target_account.user_id=r.target_user_id
        left join works w on w.work_id=r.target_work_id
        left join inkfig_internal.visible_works visible on visible.work_id=w.work_id
        left join user_accounts work_owner on work_owner.user_id=w.owner_user_id
        where {match}
          and (cast(:target_type as text) is null or r.target_type=cast(:target_type as text))
        order by {order} {direction}, r.report_id {direction} limit :limit offset :cursor
    """), parameters)).mappings().all()
    items = []
    storage = avatar_storage_for(get_settings()) if any(row["reporter_avatar_path"] for row in rows[:limit]) else None
    for row in rows[:limit]:
        data = dict(row)
        role = data.pop("reporter_role", None)
        can_report = data.pop("can_report", False)
        data["reporter_can_be_restricted"] = bool(
            role and data.get("reporter_user_id") != principal.user_id
            and can_manage_role(principal.role, Role(role))
            and (can_report or data.get("reporter_reporting_blocked"))
        )
        path = data.pop("reporter_avatar_path")
        items.append(ReportItem(**data, reporter_avatar_url=storage.public_url(path) if storage and path else None))
    return ReportPage(items=items, next_cursor=cursor + limit if len(rows) > limit else None, total=type_counts[target_type or "all"], type_counts=type_counts, queue_counts=queues)


@router.patch("/{report_id}", status_code=204)
async def review_report(report_id: UUID, request: ReviewReportRequest, principal: Annotated[Principal, Depends(require_permission("reports.manage"))], session: Annotated[AsyncSession, Depends(get_database_session)]) -> Response:
    notes = " ".join(request.notes.split()) if request.notes else None
    result = await session.execute(text("""
        select inkfig_internal.take_report_action(:report_id,:reviewer,:status,:notes)
    """), {"status": request.status, "reviewer": principal.user_id, "notes": notes, "report_id": report_id})
    if result.scalar_one_or_none() is None:
        await raise_report_conflict(session, report_id)
    await session.commit()
    await notify_report_managers(session)
    return Response(status_code=204)


async def raise_report_conflict(session: AsyncSession, report_id: UUID) -> NoReturn:
    exists = await session.scalar(text("select report_id from content_reports where report_id=:id"), {"id": report_id})
    if exists is None:
        raise HTTPException(404, "Report not found.")
    raise HTTPException(409, "This report has changed. Refresh and try again.")


@router.post("/{report_id}/suspend-user", status_code=204)
async def suspend_report_target(
    report_id: UUID,
    request: ChangeStatusRequest,
    principal: Annotated[Principal, Depends(require_permission("reports.manage"))],
    actor: Annotated[Principal, Depends(require_permission("users.status.manage"))],
    session: Annotated[AsyncSession, Depends(get_database_session)],
    app: Annotated[AdministrationService, Depends(administration_service)],
) -> Response:
    if request.is_active:
        raise HTTPException(422, "A report can only suspend an account.")
    target = await session.scalar(text("""
        select inkfig_internal.take_report_action(:id,:actor,'suspended',:reason,:hours)
    """), {"id": report_id, "actor": principal.user_id, "reason": request.reason,
           "hours": request.duration_hours})
    if target is None:
        await raise_report_conflict(session, report_id)
    active = await session.scalar(text("""
        select account_status='active' from user_accounts where user_id=:target for update
    """), {"target": target})
    if not active:
        raise HTTPException(409, "This report has changed. Refresh and try again.")
    # The existing suspension commits the staged report update with the account change.
    await change_status(target, request, app, actor)
    await notify_report_managers(session)
    return Response(status_code=204)
