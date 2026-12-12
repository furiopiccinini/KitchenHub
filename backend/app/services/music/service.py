from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.music import MusicPlaybackState, MusicStation
from app.schemas.music import MusicStationCreate

DEFAULT_STATIONS: list[dict[str, object]] = [
    {
        "name": "Radio Paradise (Mix)",
        "stream_url": "https://stream.radioparadise.com/aac-128",
        "category": "Eclectic",
        "sort_order": 0,
    },
    {
        "name": "SomaFM Groove Salad",
        "stream_url": "https://ice1.somafm.com/groovesalad-128-mp3",
        "category": "Ambient",
        "sort_order": 1,
    },
    {
        "name": "SomaFM Drone Zone",
        "stream_url": "https://ice1.somafm.com/dronezone-128-mp3",
        "category": "Ambient",
        "sort_order": 2,
    },
]


class StationNotFoundError(Exception):
    pass


def providers() -> list[dict[str, object]]:
    return [
        {
            "id": "stream",
            "name": "Radio / URL stream",
            "available": True,
            "notes": "Riproduzione HTML5 sul dispositivo client",
        },
        {
            "id": "navidrome",
            "name": "Navidrome",
            "available": False,
            "notes": "Fase successiva",
        },
        {
            "id": "spotify",
            "name": "Spotify",
            "available": False,
            "notes": "Valutare API e account in seguito",
        },
    ]


def ensure_seeded(db: Session) -> None:
    existing = db.scalar(select(MusicStation.id).limit(1))
    if existing is None:
        for row in DEFAULT_STATIONS:
            db.add(
                MusicStation(
                    name=str(row["name"]),
                    stream_url=str(row["stream_url"]),
                    provider="stream",
                    category=str(row["category"]) if row.get("category") else None,
                    sort_order=int(row["sort_order"]),
                )
            )
        db.flush()

    state = db.get(MusicPlaybackState, 1)
    if state is None:
        first = db.scalar(select(MusicStation).order_by(MusicStation.sort_order, MusicStation.id))
        db.add(
            MusicPlaybackState(
                id=1,
                station_id=first.id if first else None,
                is_playing=False,
            )
        )
    db.commit()


def list_stations(db: Session) -> list[MusicStation]:
    ensure_seeded(db)
    stmt = select(MusicStation).order_by(MusicStation.sort_order, MusicStation.id)
    return list(db.scalars(stmt).all())


def add_station(db: Session, payload: MusicStationCreate) -> MusicStation:
    ensure_seeded(db)
    station = MusicStation(
        name=payload.name.strip(),
        stream_url=str(payload.stream_url),
        provider="stream",
        category=payload.category,
        is_favorite=payload.is_favorite,
        sort_order=1000,
    )
    db.add(station)
    db.commit()
    db.refresh(station)
    return station


def get_station(db: Session, station_id: int) -> MusicStation:
    station = db.get(MusicStation, station_id)
    if station is None:
        raise StationNotFoundError(f"Station {station_id} not found")
    return station


def get_state(db: Session) -> MusicPlaybackState:
    ensure_seeded(db)
    state = db.get(MusicPlaybackState, 1)
    assert state is not None
    return state


def play(db: Session, station_id: int | None = None) -> MusicPlaybackState:
    state = get_state(db)
    if station_id is not None:
        get_station(db, station_id)
        state.station_id = station_id
    elif state.station_id is None:
        first = db.scalar(select(MusicStation).order_by(MusicStation.sort_order, MusicStation.id))
        if first is None:
            raise StationNotFoundError("No stations available")
        state.station_id = first.id
    state.is_playing = True
    db.commit()
    db.refresh(state)
    return state


def pause(db: Session) -> MusicPlaybackState:
    state = get_state(db)
    state.is_playing = False
    db.commit()
    db.refresh(state)
    return state


def next_station(db: Session) -> MusicPlaybackState:
    state = get_state(db)
    stations = list_stations(db)
    if not stations:
        raise StationNotFoundError("No stations available")
    if state.station_id is None:
        state.station_id = stations[0].id
    else:
        ids = [station.id for station in stations]
        try:
            index = ids.index(state.station_id)
            state.station_id = ids[(index + 1) % len(ids)]
        except ValueError:
            state.station_id = stations[0].id
    state.is_playing = True
    db.commit()
    db.refresh(state)
    return state
