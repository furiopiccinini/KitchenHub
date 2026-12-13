from typing import Any, Literal

from pydantic import BaseModel, Field


class AssistantStatus(BaseModel):
    local_tools: bool = True
    cloud_ai: bool = False
    alexa: bool = False
    provider: str = "none"
    notes: str


class AssistantAskRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    ingredients: list[str] = Field(default_factory=list)


class ProposedAction(BaseModel):
    id: str
    type: Literal["add_shopping_items"]
    summary: str
    payload: dict[str, Any]


class RecipeSuggestion(BaseModel):
    id: int
    title: str
    matched_ingredients: list[str] = Field(default_factory=list)
    missing_count: int = 0


class AssistantAskResponse(BaseModel):
    reply: str
    suggestions: list[RecipeSuggestion] = Field(default_factory=list)
    proposed_actions: list[ProposedAction] = Field(default_factory=list)
    used_cloud_ai: bool = False


class AssistantConfirmRequest(BaseModel):
    action_id: str = Field(min_length=1)
    action_type: Literal["add_shopping_items"]
    payload: dict[str, Any]


class AssistantConfirmResponse(BaseModel):
    ok: bool
    message: str
