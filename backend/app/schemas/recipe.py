from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class RecipeIngredientIn(BaseModel):
    display_name: str = Field(min_length=1, max_length=200)
    quantity: float | None = None
    unit: str | None = Field(default=None, max_length=40)
    notes: str | None = Field(default=None, max_length=255)
    sort_order: int = 0


class RecipeIngredientOut(RecipeIngredientIn):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ingredient_id: int | None = None


class RecipeStepIn(BaseModel):
    instruction: str = Field(min_length=1)
    sort_order: int = 0
    timer_seconds: int | None = Field(default=None, ge=0)


class RecipeStepOut(RecipeStepIn):
    model_config = ConfigDict(from_attributes=True)

    id: int


class RecipeBase(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    servings: int | None = Field(default=None, ge=1)
    prep_time_minutes: int | None = Field(default=None, ge=0)
    cook_time_minutes: int | None = Field(default=None, ge=0)
    difficulty: str | None = Field(default=None, max_length=32)
    category: str | None = Field(default=None, max_length=80)
    cuisine: str | None = Field(default=None, max_length=80)
    source_url: str | None = Field(default=None, max_length=500)
    source_name: str | None = Field(default=None, max_length=200)
    image_path: str | None = Field(default=None, max_length=500)
    rating: float | None = Field(default=None, ge=0, le=5)
    personal_notes: str | None = None
    is_favorite: bool = False


class RecipeCreate(RecipeBase):
    ingredients: list[RecipeIngredientIn] = Field(default_factory=list)
    steps: list[RecipeStepIn] = Field(default_factory=list)


class RecipeUpdate(RecipeCreate):
    """Full replacement payload for PUT."""


class RecipeSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    category: str | None = None
    cuisine: str | None = None
    prep_time_minutes: int | None = None
    cook_time_minutes: int | None = None
    servings: int | None = None
    is_favorite: bool
    rating: float | None = None
    updated_at: datetime


class RecipeOut(RecipeBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
    ingredients: list[RecipeIngredientOut] = Field(default_factory=list)
    steps: list[RecipeStepOut] = Field(default_factory=list)


class RecipeImportRequest(BaseModel):
    url: HttpUrl


class RecipeImportPreview(BaseModel):
    """Draft extracted from a page; not persisted until the client POSTs /recipes."""

    source_url: str
    source_name: str | None = None
    title: str
    description: str | None = None
    servings: int | None = None
    prep_time_minutes: int | None = None
    cook_time_minutes: int | None = None
    category: str | None = None
    cuisine: str | None = None
    image_path: str | None = None
    ingredients: list[RecipeIngredientIn] = Field(default_factory=list)
    steps: list[RecipeStepIn] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class IngredientOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    normalized_name: str
    category: str | None = None
