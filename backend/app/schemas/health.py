from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = Field(examples=["ok"])
    app: str
    env: str
    database: str = Field(description="Connectivity check result", examples=["ok"])
