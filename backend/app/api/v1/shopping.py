from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.shopping import (
    FromRecipeResult,
    ShoppingItemCreate,
    ShoppingItemOut,
    ShoppingItemUpdate,
    ShoppingListCreate,
    ShoppingListOut,
)
from app.services.recipes.service import RecipeNotFoundError
from app.services.shopping import service as shopping_service

router = APIRouter(tags=["shopping"])


def _list_out(shopping_list) -> ShoppingListOut:
    items = shopping_list.items or []
    return ShoppingListOut(
        id=shopping_list.id,
        name=shopping_list.name,
        created_at=shopping_list.created_at,
        updated_at=shopping_list.updated_at,
        item_count=len(items),
        unchecked_count=sum(1 for item in items if not item.is_checked),
    )


@router.get("/shopping-lists", response_model=list[ShoppingListOut])
def list_shopping_lists(db: Session = Depends(get_db)) -> list[ShoppingListOut]:
    shopping_service.ensure_default_list(db)
    rows = shopping_service.list_shopping_lists(db)
    return [_list_out(row) for row in rows]


@router.post(
    "/shopping-lists",
    response_model=ShoppingListOut,
    status_code=status.HTTP_201_CREATED,
)
def create_shopping_list(
    payload: ShoppingListCreate,
    db: Session = Depends(get_db),
) -> ShoppingListOut:
    shopping_list = shopping_service.create_shopping_list(db, payload)
    shopping_list = shopping_service.get_shopping_list(db, shopping_list.id)
    return _list_out(shopping_list)


@router.get("/shopping-lists/{list_id}/items", response_model=list[ShoppingItemOut])
def list_items(list_id: int, db: Session = Depends(get_db)) -> list[ShoppingItemOut]:
    try:
        items = shopping_service.list_items(db, list_id)
    except shopping_service.ShoppingListNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return [ShoppingItemOut.model_validate(item) for item in items]


@router.post(
    "/shopping-lists/{list_id}/items",
    response_model=ShoppingItemOut,
    status_code=status.HTTP_201_CREATED,
)
def add_item(
    list_id: int,
    payload: ShoppingItemCreate,
    db: Session = Depends(get_db),
) -> ShoppingItemOut:
    try:
        item = shopping_service.add_item(db, list_id, payload)
    except shopping_service.ShoppingListNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return ShoppingItemOut.model_validate(item)


@router.patch("/shopping-items/{item_id}", response_model=ShoppingItemOut)
def update_item(
    item_id: int,
    payload: ShoppingItemUpdate,
    db: Session = Depends(get_db),
) -> ShoppingItemOut:
    try:
        item = shopping_service.update_item(db, item_id, payload)
    except shopping_service.ShoppingItemNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return ShoppingItemOut.model_validate(item)


@router.delete("/shopping-items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: int, db: Session = Depends(get_db)) -> Response:
    try:
        shopping_service.delete_item(db, item_id)
    except shopping_service.ShoppingItemNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/shopping-lists/{list_id}/from-recipe/{recipe_id}",
    response_model=FromRecipeResult,
)
def add_from_recipe(
    list_id: int,
    recipe_id: int,
    db: Session = Depends(get_db),
) -> FromRecipeResult:
    try:
        added, skipped = shopping_service.add_from_recipe(db, list_id, recipe_id)
    except shopping_service.ShoppingListNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except RecipeNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return FromRecipeResult(
        added=len(added),
        skipped=skipped,
        items=[ShoppingItemOut.model_validate(item) for item in added],
    )
