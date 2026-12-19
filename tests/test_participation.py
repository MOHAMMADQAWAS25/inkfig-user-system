from dataclasses import replace
from typing import Any, Literal
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from pydantic import ValidationError

from src.app.services.participation import ParticipationService
from src.entities.dto.participation import ParticipationDenied, ParticipationRequest, ParticipationState
from src.entities.dto.email_code_rate_limit import EmailCodeRateDecision

pytestmark = pytest.mark.asyncio


def setup_service() -> Any:
    store, mail, limits = AsyncMock(), AsyncMock(), AsyncMock()
    store.retry_after.return_value = 35
    store.load.return_value = ParticipationState("12345678@students.hebron.edu", b"fp", "Student", "Spring", False, None, 0, 0)
    limits.reserve_send.return_value = EmailCodeRateDecision(allowed=True, retry_after_seconds=60, hourly_limit_reached=False)
    return ParticipationService(store, limits, mail, "test-only", 10, 5, 60, 5, 3600)


@pytest.mark.parametrize("action", ["status", "send", "verify"])
@pytest.mark.parametrize("reason", ["not_eligible", "blocked", "college", "closed", "resubmission"])
async def test_eligibility_first(action: Literal["status", "send", "verify"], reason: str) -> None:
    service = setup_service()
    service.store.load.side_effect = ParticipationDenied(reason)
    with pytest.raises(ParticipationDenied, match=reason):
        await service.run(uuid4(), uuid4(), ParticipationRequest(action=action, code="123456" if action == "verify" else None))
    service.mail.send_participation_code.assert_not_awaited()
    service.limits.reserve_send.assert_not_awaited()
    service.store.confirm.assert_not_awaited()


async def test_codes_are_scoped_and_only_sent_on_request() -> None:
    service = setup_service()
    user, event, source = uuid4(), uuid4(), uuid4()
    state = service.store.load.return_value
    result = await service.run(user, event, ParticipationRequest(action="status", source_id=source))
    assert result.resend_after_seconds == 35
    assert result.masked_email == "12****78@students.hebron.edu"
    service.store.load.assert_awaited_once_with(user, event, source, lock=False)
    service.mail.send_participation_code.assert_not_awaited()
    sent = await service.run(user, event, ParticipationRequest(action="send"))
    assert sent.expires_in_seconds == 600 and sent.resend_after_seconds == 60
    address, _, _, code, minutes = service.mail.send_participation_code.await_args.args
    assert address == state.email and minutes == 10 and len(code) == 6
    digest = service.store.issue.await_args.args[3]
    assert digest != code
    service.store.load.return_value = replace(state, code_hash=digest, remaining=600)
    request = ParticipationRequest(action="verify", code=code)
    for uid, eid in [(uuid4(), event), (user, uuid4())]:
        with pytest.raises(ParticipationDenied, match="invalid"):
            await service.run(uid, eid, request)
    assert (await service.run(user, event, request)).verified
    service.store.confirm.assert_awaited_once_with(user, event, state.fingerprint)
    service.store.load.return_value = replace(state, verified=True)
    assert (await service.run(user, event, ParticipationRequest(action="send"))).verified
    service.mail.send_participation_code.assert_awaited_once()


async def test_expired_attempt_limit_and_rate_limit() -> None:
    service = setup_service()
    user, event = uuid4(), uuid4()
    request = ParticipationRequest(action="verify", code="000000")
    with pytest.raises(ParticipationDenied, match="expired"):
        await service.run(user, event, request)
    service.store.load.return_value = replace(service.store.load.return_value, code_hash="bad", remaining=60, attempts=4)
    with pytest.raises(ParticipationDenied, match="attempts"):
        await service.run(user, event, request)
    service.store.fail.assert_awaited_once_with(user, event, True)
    service.limits.reserve_send.return_value = EmailCodeRateDecision(allowed=False, retry_after_seconds=51, hourly_limit_reached=False)
    with pytest.raises(ParticipationDenied, match="limited") as error:
        await service.run(user, event, ParticipationRequest(action="send"))
    assert error.value.retry_after == 51
    service.mail.send_participation_code.assert_not_awaited()
    with pytest.raises(ValidationError):
        ParticipationRequest.model_validate({"action":"send", "email":"other@example.com"})


async def test_verified_student_can_return_for_more_than_ten_uploads_without_new_mail() -> None:
    service = setup_service()
    user, event = uuid4(), uuid4()
    service.store.load.return_value = replace(service.store.load.return_value, verified=True)
    for _ in range(12):
        assert (await service.run(user, event, ParticipationRequest(action="status"))).verified
    assert service.store.load.await_count == 12
    service.mail.send_participation_code.assert_not_awaited()
    service.limits.reserve_send.assert_not_awaited()
