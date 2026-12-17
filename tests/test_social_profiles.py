from uuid import UUID, uuid4

import pytest

from src.app.services.social_profile_service import SocialProfileService
from src.entities.dto.social_profile import (
    ProfileAccountSummary,
    ProfileSearchResult,
    PublicProfileResponse,
)
from src.entities.exceptions.social_profile import (
    CannotFollowSelfError,
    ProfileNotFoundError,
)


class SocialProfileRepositoryStub:
    def __init__(self) -> None:
        self.profile_id = uuid4()
        self.follow_calls: list[tuple[object, object, bool]] = []
        self.available = True
        self.search_query: str | None = None
        self.search_limit: int | None = None
        self.search_offset: int | None = None
        self.search_results = [
            ProfileSearchResult(
                user_id=self.profile_id,
                full_name="InkFig Artist",
                avatar_url="https://cdn.example/avatar.webp",
            )
        ]

    async def get_profile(
        self, profile_user_id: UUID, viewer_user_id: UUID
    ) -> PublicProfileResponse | None:
        if not self.available:
            return None
        return PublicProfileResponse(
            user_id=profile_user_id,
            full_name="InkFig Artist",
            avatar_url=None,
            follower_count=3,
            following_count=2,
            like_count=9,
            is_following=False,
            is_self=profile_user_id == viewer_user_id,
        )

    async def search_profiles(
        self, query: str, limit: int, offset: int
    ) -> list[ProfileSearchResult]:
        self.search_query = query
        self.search_limit = limit
        self.search_offset = offset
        return self.search_results[offset : offset + limit]

    async def list_followers(
        self, profile_user_id: UUID, viewer_user_id: UUID, limit: int, offset: int
    ) -> list[ProfileAccountSummary] | None:
        return [] if self.available else None

    async def list_following(
        self, profile_user_id: UUID, viewer_user_id: UUID, limit: int, offset: int
    ) -> list[ProfileAccountSummary] | None:
        return [] if self.available else None

    async def set_follow(
        self, follower_user_id: UUID, followed_user_id: UUID, following: bool
    ) -> bool:
        self.follow_calls.append((follower_user_id, followed_user_id, following))
        return self.available


@pytest.mark.asyncio
async def test_follow_and_unfollow_are_scoped_to_authenticated_user() -> None:
    repository = SocialProfileRepositoryStub()
    service = SocialProfileService(repository)
    viewer_id = uuid4()

    await service.set_follow(viewer_id, repository.profile_id, True)
    await service.set_follow(viewer_id, repository.profile_id, False)

    assert repository.follow_calls == [
        (viewer_id, repository.profile_id, True),
        (viewer_id, repository.profile_id, False),
    ]


@pytest.mark.asyncio
async def test_user_cannot_follow_self() -> None:
    repository = SocialProfileRepositoryStub()
    service = SocialProfileService(repository)
    viewer_id = uuid4()

    with pytest.raises(CannotFollowSelfError):
        await service.set_follow(viewer_id, viewer_id, True)

    assert repository.follow_calls == []


@pytest.mark.asyncio
async def test_inactive_or_missing_profile_is_not_exposed() -> None:
    repository = SocialProfileRepositoryStub()
    repository.available = False
    service = SocialProfileService(repository)

    with pytest.raises(ProfileNotFoundError):
        await service.get_profile(repository.profile_id, uuid4())


@pytest.mark.asyncio
async def test_profile_search_normalizes_the_live_query() -> None:
    repository = SocialProfileRepositoryStub()
    service = SocialProfileService(repository)

    results, next_cursor = await service.search_profiles(
        "  Mohammad   Qawasmi ", 8, 0
    )

    assert repository.search_query == "Mohammad Qawasmi"
    assert results[0].user_id == repository.profile_id
    assert repository.search_limit == 9
    assert repository.search_offset == 0
    assert next_cursor is None
    assert results[0].avatar_url == "https://cdn.example/avatar.webp"


@pytest.mark.asyncio
async def test_profile_search_returns_a_continuation_cursor() -> None:
    repository = SocialProfileRepositoryStub()
    repository.search_results = [
        ProfileSearchResult(user_id=uuid4(), full_name=f"Artist {index}")
        for index in range(3)
    ]
    service = SocialProfileService(repository)

    results, next_cursor = await service.search_profiles("Artist", 2, 0)

    assert len(results) == 2
    assert next_cursor == 2
    assert repository.search_limit == 3


@pytest.mark.parametrize("value, expected", [("م", "م"), ("x", "x"), ("%", "!%"), ("_", "!_"), ("!_%", "!!!_!%")])
def test_profile_name_query_treats_wildcards_literally(value: str, expected: str) -> None:
    from src.infrastructure.repositories.social_profile_repository import _literal_name_query

    assert _literal_name_query(value) == expected


@pytest.mark.asyncio
async def test_single_letter_search_and_empty_input() -> None:
    from fastapi import HTTPException
    from src.interface.api.routes.social_profiles import search_profiles

    repo = SocialProfileRepositoryStub()
    service = SocialProfileService(repo)
    await search_profiles(service, " م ", 8, 0)
    assert repo.search_query == "م"
    with pytest.raises(HTTPException) as error:
        await search_profiles(service, " ", 8, 0)
    assert error.value.status_code == 422
