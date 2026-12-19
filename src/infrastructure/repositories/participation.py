from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from src.entities.dto.participation import ParticipationDenied, ParticipationState


class SqlParticipationStore:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def retry_after(self, identifier: str, cooldown: int) -> int:
        remaining = await self.session.scalar(text("""
            select greatest(0,ceil(extract(epoch from (
                greatest(blocked_until,last_sent_at+make_interval(secs=>:cooldown))-clock_timestamp()
            ))))::int from public.email_code_rate_limits
            where scope='participation' and identifier_hash=:identifier
        """), {"cooldown": cooldown, "identifier": identifier})
        return int(remaining or 0)

    async def load(self, user: UUID, event: UUID, source: UUID | None, *, lock: bool) -> ParticipationState:
        params = {"uid": user, "eid": event, "source": source}
        if lock:
            await self.session.execute(text("select pg_advisory_xact_lock(hashtextextended(:pair, 0))"),
                                       {"pair": f"participation:{user}:{event}"})
        reason = await self.session.scalar(text(
            "select inkfig_internal.submission_denial(:uid,:eid,:source)"
        ), params)
        if reason:
            raise ParticipationDenied(reason)
        row = (await self.session.execute(text("""
            with student as (
                select lower(btrim(a.email)) as email, p.full_name, e.name,
                    inkfig_internal.participation_fingerprint(a.user_id,a.email,a.email_verified_at) as fp
                from public.user_accounts a join public.user_profiles p using(user_id)
                join public.exhibitions e on e.exhibition_id=:eid where a.user_id=:uid
            )
            select s.*, v.verified_at is not null as verified, c.code_hash, c.attempts,
                greatest(0,ceil(extract(epoch from c.expires_at-clock_timestamp())))::int as remaining
            from student s
            left join inkfig_internal.exhibition_participation_verifications v
                on v.user_id=:uid and v.exhibition_id=:eid and v.email_fingerprint=s.fp
            left join inkfig_internal.exhibition_participation_codes c
                on c.user_id=:uid and c.exhibition_id=:eid and c.email_fingerprint=s.fp
        """), params)).mappings().first()
        if not row or not row["fp"]:
            raise ParticipationDenied("not_eligible")
        return ParticipationState(row["email"], bytes(row["fp"]), row["full_name"], row["name"],
                                  row["verified"], row["code_hash"], row["remaining"] if row["code_hash"] else 0, row["attempts"] or 0)

    async def issue(self, user: UUID, event: UUID, fingerprint: bytes, digest: str, ttl: int) -> None:
        await self.session.execute(text("""
            delete from inkfig_internal.exhibition_participation_codes
            where user_id=:uid and expires_at<=clock_timestamp()
        """), {"uid": user})
        await self.session.execute(text("""
            insert into inkfig_internal.exhibition_participation_codes
                (user_id,exhibition_id,email_fingerprint,code_hash,expires_at)
            values (:uid,:eid,:fp,:digest,clock_timestamp()+make_interval(mins=>:ttl))
            on conflict (user_id,exhibition_id) do update set
                email_fingerprint=excluded.email_fingerprint,code_hash=excluded.code_hash,
                expires_at=excluded.expires_at,attempts=0
        """), {"uid": user, "eid": event, "fp": fingerprint, "digest": digest, "ttl": ttl})
        await self.session.commit()

    async def fail(self, user: UUID, event: UUID, exhausted: bool) -> None:
        await self.session.execute(text("""
            update inkfig_internal.exhibition_participation_codes
            set attempts=attempts+1, code_hash=case when :exhausted then '' else code_hash end
            where user_id=:uid and exhibition_id=:eid
        """), {"uid": user, "eid": event, "exhausted": exhausted})
        await self.session.commit()

    async def confirm(self, user: UUID, event: UUID, fingerprint: bytes) -> None:
        saved = await self.session.scalar(text("""
            with used as (
                delete from inkfig_internal.exhibition_participation_codes
                where user_id=:uid and exhibition_id=:eid and email_fingerprint=:fp
                    and expires_at>clock_timestamp() returning *
            )
            insert into inkfig_internal.exhibition_participation_verifications
                (user_id,exhibition_id,email_fingerprint)
            select user_id,exhibition_id,email_fingerprint from used
            on conflict (user_id,exhibition_id) do update
                set verified_at=clock_timestamp(),email_fingerprint=excluded.email_fingerprint
            returning true
        """), {"uid": user, "eid": event, "fp": fingerprint})
        if not saved:
            raise ParticipationDenied("expired")
        await self.session.commit()
