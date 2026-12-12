from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ShoppingListCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)


class ShoppingListOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    created_at: datetime
    updated_at: datetime
    item_count: int = 0
    unchecked_count: int = 0


class ShoppingItemCreate(BaseModel):
    display_name: str = Field(min_length=1, max_length=200)
    quantity: float | None = None
    unit: str | None = Field(default=None, max_length=40)
    category: str | None = Field(default=None, max_length=80)
    notes: str | None = None
    is_checked: bool = False


class ShoppingItemUpdate(BaseModel):
    display_name: str | None = Field(default=None, min_length=1, max_length=200)
    quantity: float | None = None
    unit: str | None = Field(default=None, max_length=40)
    category: str | None = Field(default=None, max_length=80)
    notes: str | None = None
    is_checked: bool | None = None


class ShoppingItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    list_id: int
    display_name: str
    normalized_name: str | None = None
    quantity: float | None = None
    unit: str | None = None
    category: str | None = None
    is_checked: bool
    notes: str | None = None
    created_at: datetime
    updated_at: datetime


class FromRecipeResult(BaseModel):
    added: int
    skipped: int
    items: list[ShoppingItemOut] = Field(default_factory=list)
