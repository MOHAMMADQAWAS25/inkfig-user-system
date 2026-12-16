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
from src.interface.dependencies.authorization import Principal, require_permission
from src.app.services.administration_service import AdministrationService
from src.entities.dto.administration import ChangeStatusRequest
from src.interface.api.routes.administration import change_status, service as administration_service

router = APIRouter(prefix="/reports", tags=["reports"])
ReasonCode = Literal["harassment", "hate_speech", "explicit_content", "violence", "spam", "copyright", "impersonation", "other"]
ReportStatus = Literal["pending", "reviewed", "dismissed", "actioned"]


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
    status: Literal["reviewed", "dismissed"]
    notes: str | None = Field(default=None, max_length=2000)


class ReportItem(BaseModel):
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


class PendingReportCount(BaseModel):
    pending_count: int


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
        select ua.user_id,ua.reporting_blocked, ur.role_code from user_accounts ua
        join user_roles ur on ur.user_id=ua.user_id
        where ua.user_id=:user_id for share of ur for update of ua
    """), {"user_id": user_id})).mappings().first()
    if row is None:
        raise HTTPException(404, "Account not found.")
    if row["role_code"] not in {"user", "supervisor"}:
        raise HTTPException(403, "Administrator reporting access cannot be restricted here.")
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
    count = await session.scalar(text("select count(*) from content_reports where status='pending'"))
    return PendingReportCount(pending_count=int(count or 0))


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
        work_exists = await session.scalar(text("select exists(select 1 from inkfig_internal.visible_works where work_id=:work_id and owner_user_id=:owner_id and status='published')"), {"work_id": request.target_work_id, "owner_id": request.target_user_id})
        if not work_exists:
            raise HTTPException(404, "The reported work is unavailable.")
    try:
        await session.execute(text("insert into content_reports(reporter_user_id,target_type,target_user_id,target_work_id,reason_code,details) values(:reporter,:target_type,:target_user,:target_work,:reason,:details)"), {"reporter": principal.user_id, "target_type": request.target_type, "target_user": request.target_user_id, "target_work": request.target_work_id, "reason": request.reason_code, "details": request.details})
        await session.commit()
        await notify_report_managers(session)
    except IntegrityError as error:
        await session.rollback()
        raise HTTPException(409, "You have already reported this subject.") from error
    return Response(status_code=204)


@router.get("", response_model=ReportPage)
async def list_reports(
    _: Annotated[Principal, Depends(require_permission("reports.manage"))],
    session: Annotated[AsyncSession, Depends(get_database_session)],
    status: str | None = Query(default=None, pattern="^(pending|reviewed|dismissed|actioned)$"),
    limit: int = Query(25, ge=1, le=100), cursor: int = Query(0, ge=0, le=100_000),
    target_type: Literal["work", "user"] | None = None,
    reason_code: str | None = Query(default=None, pattern="^(harassment|hate_speech|sexual_content|explicit_content|violence|spam|copyright|impersonation|other)$"),
    sort: Literal["newest", "oldest"] = "newest",
) -> ReportPage:
    parameters = {"status": status, "reason": reason_code, "target_type": target_type, "limit": limit + 1, "cursor": cursor}
    # Tab totals share status/reason scope but not the selected type; never count only a page.
    counts = (await session.execute(text("""
        select count(*) as all_count,
            count(*) filter (where target_type='work') as work_count,
            count(*) filter (where target_type='user') as user_count
        from content_reports r
        where (cast(:status as text) is null or r.status=cast(:status as text))
          and (cast(:reason as text) is null or r.reason_code=cast(:reason as text))
    """), {"status": status, "reason": reason_code})).mappings().one()
    type_counts = {"all": int(counts["all_count"]), "work": int(counts["work_count"]), "user": int(counts["user_count"])}
    direction = "asc" if sort == "oldest" else "desc"
    rows = (await session.execute(text(f"""
        select r.*, coalesce(reporter.full_name,'Unknown account') reporter_name,
               reporter.avatar_object_path reporter_avatar_path,
               coalesce(reporter_account.reporting_blocked,false) and
               coalesce(inkfig_internal.block_until(reporter_account.user_id,'reporting'),'infinity')>statement_timestamp() reporter_reporting_blocked,
               coalesce(reporter_account.user_id is not null and reporter_role.role_code in ('user','supervisor'),false) reporter_can_be_restricted,
               coalesce(target.full_name,'Removed account') target_user_name, w.title target_work_title,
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
        where (cast(:status as text) is null or r.status=cast(:status as text))
          and (cast(:reason as text) is null or r.reason_code=cast(:reason as text))
          and (cast(:target_type as text) is null or r.target_type=cast(:target_type as text))
        order by r.created_at {direction}, r.report_id {direction} limit :limit offset :cursor
    """), parameters)).mappings().all()
    items = []
    storage = avatar_storage_for(get_settings()) if any(row["reporter_avatar_path"] for row in rows[:limit]) else None
    for row in rows[:limit]:
        data = dict(row)
        path = data.pop("reporter_avatar_path")
        items.append(ReportItem(**data, reporter_avatar_url=storage.public_url(path) if storage and path else None))
    return ReportPage(items=items, next_cursor=cursor + limit if len(rows) > limit else None, total=type_counts[target_type or "all"], type_counts=type_counts)


@router.patch("/{report_id}", status_code=204)
async def review_report(report_id: UUID, request: ReviewReportRequest, principal: Annotated[Principal, Depends(require_permission("reports.manage"))], session: Annotated[AsyncSession, Depends(get_database_session)]) -> Response:
    notes = " ".join(request.notes.split()) if request.notes else None
    result = await session.execute(text("""
        update content_reports set status=:status, reviewer_user_id=:reviewer,
            reviewer_notes=:notes, reviewed_at=now()
        where report_id=:report_id and (status='pending' or (status='reviewed' and :status='dismissed'))
        returning report_id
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
        update content_reports set status='actioned', reviewer_user_id=:actor, reviewed_at=now()
        where report_id=:id and status <> 'dismissed'
        returning target_user_id
    """), {"id": report_id, "actor": principal.user_id})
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
