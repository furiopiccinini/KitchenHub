from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class MusicStationCreate(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    stream_url: HttpUrl
    category: str | None = Field(default=None, max_length=80)
    is_favorite: bool = False


class MusicStationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    stream_url: str
    provider: str
    category: str | None = None
    is_favorite: bool
    sort_order: int


class MusicProviderOut(BaseModel):
    id: str
    name: str
    available: bool
    notes: str


class MusicStatusOut(BaseModel):
    is_playing: bool
    station: MusicStationOut | None = None
    updated_at: datetime | None = None
    providers: list[MusicProviderOut] = Field(default_factory=list)


class MusicPlayRequest(BaseModel):
    station_id: int | None = None
