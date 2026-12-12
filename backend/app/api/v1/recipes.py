from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.recipe import (
    RecipeCreate,
    RecipeImportPreview,
    RecipeImportRequest,
    RecipeOut,
    RecipeSummary,
    RecipeUpdate,
)
from app.services.recipes import service as recipes_service
from app.services.recipes.import_url import ImportUrlError, fetch_and_extract_recipe

router = APIRouter(prefix="/recipes", tags=["recipes"])


class FavoriteBody(BaseModel):
    is_favorite: bool


@router.get("", response_model=list[RecipeSummary])
def list_recipes(
    q: str | None = Query(default=None, description="Search title/category/cuisine"),
    category: str | None = None,
    favorites: bool = False,
    db: Session = Depends(get_db),
) -> list[RecipeSummary]:
    rows = recipes_service.list_recipes(
        db, q=q, category=category, favorites_only=favorites
    )
    return [RecipeSummary.model_validate(row) for row in rows]


@router.post("", response_model=RecipeOut, status_code=status.HTTP_201_CREATED)
def create_recipe(payload: RecipeCreate, db: Session = Depends(get_db)) -> RecipeOut:
    recipe = recipes_service.create_recipe(db, payload)
    return RecipeOut.model_validate(recipe)


@router.post("/import-url", response_model=RecipeImportPreview)
def import_recipe_url(payload: RecipeImportRequest) -> RecipeImportPreview:
    try:
        return fetch_and_extract_recipe(str(payload.url))
    except ImportUrlError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc


@router.get("/{recipe_id}", response_model=RecipeOut)
def get_recipe(recipe_id: int, db: Session = Depends(get_db)) -> RecipeOut:
    try:
        recipe = recipes_service.get_recipe(db, recipe_id)
    except recipes_service.RecipeNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return RecipeOut.model_validate(recipe)


@router.put("/{recipe_id}", response_model=RecipeOut)
def update_recipe(
    recipe_id: int,
    payload: RecipeUpdate,
    db: Session = Depends(get_db),
) -> RecipeOut:
    try:
        recipe = recipes_service.update_recipe(db, recipe_id, payload)
    except recipes_service.RecipeNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return RecipeOut.model_validate(recipe)


@router.delete("/{recipe_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_recipe(recipe_id: int, db: Session = Depends(get_db)) -> Response:
    try:
        recipes_service.delete_recipe(db, recipe_id)
    except recipes_service.RecipeNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/{recipe_id}/duplicate",
    response_model=RecipeOut,
    status_code=status.HTTP_201_CREATED,
)
def duplicate_recipe(recipe_id: int, db: Session = Depends(get_db)) -> RecipeOut:
    try:
        recipe = recipes_service.duplicate_recipe(db, recipe_id)
    except recipes_service.RecipeNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return RecipeOut.model_validate(recipe)


@router.patch("/{recipe_id}/favorite", response_model=RecipeOut)
def set_favorite(
    recipe_id: int,
    payload: FavoriteBody,
    db: Session = Depends(get_db),
) -> RecipeOut:
    try:
        recipe = recipes_service.set_favorite(db, recipe_id, payload.is_favorite)
    except recipes_service.RecipeNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return RecipeOut.model_validate(recipe)
