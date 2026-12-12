from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.recipe import Recipe
from app.models.shopping import ShoppingItem, ShoppingList
from app.schemas.shopping import ShoppingItemCreate, ShoppingItemUpdate, ShoppingListCreate
from app.services.recipes.normalize import normalize_ingredient_name
from app.services.recipes.service import get_recipe


class ShoppingListNotFoundError(Exception):
    pass


class ShoppingItemNotFoundError(Exception):
    pass


def _touch_list(shopping_list: ShoppingList) -> None:
    # force updated_at change via attribute touch for SQLite
    shopping_list.name = shopping_list.name


def list_shopping_lists(db: Session) -> list[ShoppingList]:
    stmt = (
        select(ShoppingList)
        .options(selectinload(ShoppingList.items))
        .order_by(ShoppingList.updated_at.desc())
    )
    return list(db.scalars(stmt).all())


def ensure_default_list(db: Session) -> ShoppingList:
    existing = db.scalar(select(ShoppingList).order_by(ShoppingList.id.asc()).limit(1))
    if existing:
        return existing
    shopping_list = ShoppingList(name="Spesa di casa")
    db.add(shopping_list)
    db.commit()
    db.refresh(shopping_list)
    return shopping_list


def get_shopping_list(db: Session, list_id: int) -> ShoppingList:
    shopping_list = db.scalar(
        select(ShoppingList)
        .options(selectinload(ShoppingList.items))
        .where(ShoppingList.id == list_id)
    )
    if shopping_list is None:
        raise ShoppingListNotFoundError(f"Shopping list {list_id} not found")
    return shopping_list


def create_shopping_list(db: Session, payload: ShoppingListCreate) -> ShoppingList:
    shopping_list = ShoppingList(name=payload.name.strip())
    db.add(shopping_list)
    db.commit()
    db.refresh(shopping_list)
    return shopping_list


def list_items(db: Session, list_id: int) -> list[ShoppingItem]:
    shopping_list = get_shopping_list(db, list_id)
    return list(shopping_list.items)


def add_item(db: Session, list_id: int, payload: ShoppingItemCreate) -> ShoppingItem:
    shopping_list = get_shopping_list(db, list_id)
    item = ShoppingItem(
        list_id=shopping_list.id,
        display_name=payload.display_name.strip(),
        normalized_name=normalize_ingredient_name(payload.display_name),
        quantity=payload.quantity,
        unit=payload.unit,
        category=payload.category,
        notes=payload.notes,
        is_checked=payload.is_checked,
    )
    db.add(item)
    _touch_list(shopping_list)
    db.commit()
    db.refresh(item)
    return item


def get_item(db: Session, item_id: int) -> ShoppingItem:
    item = db.get(ShoppingItem, item_id)
    if item is None:
        raise ShoppingItemNotFoundError(f"Shopping item {item_id} not found")
    return item


def update_item(db: Session, item_id: int, payload: ShoppingItemUpdate) -> ShoppingItem:
    item = get_item(db, item_id)
    data = payload.model_dump(exclude_unset=True)
    if "display_name" in data and data["display_name"] is not None:
        item.display_name = data["display_name"].strip()
        item.normalized_name = normalize_ingredient_name(item.display_name)
    if "quantity" in data:
        item.quantity = data["quantity"]
    if "unit" in data:
        item.unit = data["unit"]
    if "category" in data:
        item.category = data["category"]
    if "notes" in data:
        item.notes = data["notes"]
    if "is_checked" in data and data["is_checked"] is not None:
        item.is_checked = data["is_checked"]

    shopping_list = get_shopping_list(db, item.list_id)
    _touch_list(shopping_list)
    db.commit()
    db.refresh(item)
    return item


def delete_item(db: Session, item_id: int) -> None:
    item = get_item(db, item_id)
    list_id = item.list_id
    db.delete(item)
    shopping_list = get_shopping_list(db, list_id)
    _touch_list(shopping_list)
    db.commit()


def add_from_recipe(db: Session, list_id: int, recipe_id: int) -> tuple[list[ShoppingItem], int]:
    shopping_list = get_shopping_list(db, list_id)
    recipe: Recipe = get_recipe(db, recipe_id)

    existing_names = {
        (item.normalized_name or "")
        for item in shopping_list.items
        if not item.is_checked and item.normalized_name
    }

    added: list[ShoppingItem] = []
    skipped = 0
    for ingredient in recipe.ingredients:
        normalized = normalize_ingredient_name(ingredient.display_name)
        if normalized and normalized in existing_names:
            skipped += 1
            continue
        item = ShoppingItem(
            list_id=shopping_list.id,
            display_name=ingredient.display_name,
            normalized_name=normalized or None,
            quantity=ingredient.quantity,
            unit=ingredient.unit,
            category=recipe.category,
            notes=f"Da: {recipe.title}",
            is_checked=False,
        )
        db.add(item)
        added.append(item)
        if normalized:
            existing_names.add(normalized)

    _touch_list(shopping_list)
    db.commit()
    for item in added:
        db.refresh(item)
    return added, skipped
