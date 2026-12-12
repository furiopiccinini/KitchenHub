from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.music import (
    MusicPlayRequest,
    MusicProviderOut,
    MusicStationCreate,
    MusicStationOut,
    MusicStatusOut,
)
from app.services.music import service as music_service

router = APIRouter(prefix="/music", tags=["music"])


def _status_out(db: Session) -> MusicStatusOut:
    state = music_service.get_state(db)
    station = None
    if state.station_id is not None:
        try:
            station = MusicStationOut.model_validate(
                music_service.get_station(db, state.station_id)
            )
        except music_service.StationNotFoundError:
            station = None
    return MusicStatusOut(
        is_playing=state.is_playing,
        station=station,
        updated_at=state.updated_at,
        providers=[MusicProviderOut.model_validate(row) for row in music_service.providers()],
    )


@router.get("/status", response_model=MusicStatusOut)
def music_status(db: Session = Depends(get_db)) -> MusicStatusOut:
    return _status_out(db)


@router.get("/providers", response_model=list[MusicProviderOut])
def music_providers() -> list[MusicProviderOut]:
    return [MusicProviderOut.model_validate(row) for row in music_service.providers()]


@router.get("/stations", response_model=list[MusicStationOut])
def list_stations(db: Session = Depends(get_db)) -> list[MusicStationOut]:
    return [MusicStationOut.model_validate(row) for row in music_service.list_stations(db)]


@router.post(
    "/stations",
    response_model=MusicStationOut,
    status_code=status.HTTP_201_CREATED,
)
def add_station(
    payload: MusicStationCreate,
    db: Session = Depends(get_db),
) -> MusicStationOut:
    station = music_service.add_station(db, payload)
    return MusicStationOut.model_validate(station)


@router.post("/play", response_model=MusicStatusOut)
def play(
    payload: MusicPlayRequest | None = None,
    db: Session = Depends(get_db),
) -> MusicStatusOut:
    body = payload or MusicPlayRequest()
    try:
        music_service.play(db, station_id=body.station_id)
    except music_service.StationNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return _status_out(db)


@router.post("/pause", response_model=MusicStatusOut)
def pause(db: Session = Depends(get_db)) -> MusicStatusOut:
    music_service.pause(db)
    return _status_out(db)


@router.post("/next", response_model=MusicStatusOut)
def next_station(db: Session = Depends(get_db)) -> MusicStatusOut:
    try:
        music_service.next_station(db)
    except music_service.StationNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return _status_out(db)
