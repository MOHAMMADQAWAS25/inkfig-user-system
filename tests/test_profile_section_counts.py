import sqlite3
from contextlib import closing
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock
from uuid import UUID, uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.repositories.social_profile_repository import (
    SqlAlchemySocialProfileRepository,
)


@pytest.mark.asyncio
async def test_private_counts_match_visible_sections_and_not_likes_received() -> None:
    owner, visitor = uuid4(), uuid4()
    with closing(sqlite3.connect(":memory:")) as db:
        db.row_factory = sqlite3.Row
        db.executescript("""
            attach database ':memory:' as inkfig_internal;
            create table user_profiles(user_id, full_name, avatar_object_path, is_active);
            create table user_accounts(user_id, account_status, email_verified_at);
            create table user_follows(follower_user_id, followed_user_id);
            create table inkfig_internal.visible_works(work_id, owner_user_id, status);
            create table work_likes(work_id, user_id);
            create table work_saves(work_id, user_id);
            insert into user_accounts values ('artist', 'active', 1), ('inactive', 'inactive', 1);
            insert into inkfig_internal.visible_works values
                (1, 'artist', 'published'), (2, 'inactive', 'published'), (3, 'artist', 'hidden');
        """)
        db.execute("insert into user_accounts values (?, 'active', 1)", (str(owner),))
        db.execute("insert into user_profiles values (?, 'Viewer', null, 1)", (str(owner),))
        db.executemany(
            "insert into inkfig_internal.visible_works values (?, ?, 'published')",
            [(5, str(owner)), (6, str(owner))],
        )
        # Work 4 is excluded by the visibility view.
        db.executemany("insert into work_saves values (?, ?)", [(i, str(owner)) for i in (2, 3, 4)])
        db.executemany("insert into work_likes values (?, ?)", [(i, str(owner)) for i in (1, 2, 3, 4)])

        def execute(statement: object, params: dict[str, UUID]) -> Mock:
            row = db.execute(str(statement), {k: str(v) for k, v in params.items()}).fetchone()
            data = dict(row)
            data["user_id"] = UUID(data["user_id"])
            result = Mock()
            result.mappings.return_value.first.return_value = SimpleNamespace(**data)
            return result

        session = AsyncMock(spec=AsyncSession)
        session.execute.side_effect = execute
        repo = SqlAlchemySocialProfileRepository(session, Mock())
        own = await repo.get_profile(owner, owner)
        assert own and own.like_count == 0
        assert own.model_dump(exclude_unset=True)["section_counts"] == {
            "posts": 2, "saved": 0, "likes": 1,
        }
        other = await repo.get_profile(owner, visitor)
        assert other and "section_counts" not in other.model_dump(exclude_unset=True)
        assert session.execute.await_count == 2
