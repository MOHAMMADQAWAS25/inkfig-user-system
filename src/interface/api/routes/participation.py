from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response

from src.app.services.participation import ParticipationService
from src.entities.dto.participation import ParticipationDenied, ParticipationRequest, ParticipationResult
from src.entities.exceptions.registration import EmailDeliveryError
from src.interface.dependencies.authorization import Principal, require_permission
from src.interface.dependencies.participation import participation_service

router = APIRouter(prefix="/settings/exhibitions", tags=["participation"])


@router.post("/{exhibition_id}/participation")
async def verify_participation(
    exhibition_id: UUID, request: ParticipationRequest, response: Response,
    principal: Annotated[Principal, Depends(require_permission("exhibitions.participate"))],
    service: Annotated[ParticipationService, Depends(participation_service)],
) -> ParticipationResult:
    headers = {"Cache-Control": "no-store"}
    response.headers.update(headers)
    try:
        return await service.run(principal.user_id, exhibition_id, request)
    except ParticipationDenied as error:
        if error.retry_after:
            headers["Retry-After"] = str(error.retry_after)
        status = 429 if error.retry_after else 400 if error.reason in ("invalid", "expired", "attempts") else 403
        raise HTTPException(status, error.reason, headers=headers) from None
    except EmailDeliveryError:
        raise HTTPException(503, "delivery", headers=headers) from None
