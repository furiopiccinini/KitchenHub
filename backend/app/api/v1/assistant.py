from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.db.session import get_db
from app.schemas.assistant import (
    AssistantAskRequest,
    AssistantAskResponse,
    AssistantConfirmRequest,
    AssistantConfirmResponse,
    AssistantStatus,
)
from app.services.assistant import service as assistant_service

router = APIRouter(prefix="/assistant", tags=["assistant"])


@router.get("/status", response_model=AssistantStatus)
def assistant_status(settings: Settings = Depends(get_settings)) -> AssistantStatus:
    return AssistantStatus.model_validate(assistant_service.status_payload(settings))


@router.post("/ask", response_model=AssistantAskResponse)
def assistant_ask(
    payload: AssistantAskRequest,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> AssistantAskResponse:
    return assistant_service.ask(
        db,
        message=payload.message,
        ingredients=payload.ingredients,
        settings=settings,
    )


@router.post("/confirm", response_model=AssistantConfirmResponse)
def assistant_confirm(
    payload: AssistantConfirmRequest,
    db: Session = Depends(get_db),
) -> AssistantConfirmResponse:
    try:
        message = assistant_service.confirm_action(
            db,
            action_id=payload.action_id,
            action_type=payload.action_type,
            payload=payload.payload,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return AssistantConfirmResponse(ok=True, message=message)
