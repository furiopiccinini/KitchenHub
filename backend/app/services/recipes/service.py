from sqlalchemy import Select, or_, select
from sqlalchemy.orm import Session, selectinload

from app.models.recipe import Ingredient, Recipe, RecipeIngredient, RecipeStep
from app.schemas.recipe import (
    RecipeCreate,
    RecipeIngredientIn,
    RecipeStepIn,
    RecipeUpdate,
)
from app.services.recipes.normalize import normalize_ingredient_name


class RecipeNotFoundError(Exception):
    pass


def _recipe_load_options():
    return (
        selectinload(Recipe.ingredients),
        selectinload(Recipe.steps),
    )


def get_recipe(db: Session, recipe_id: int) -> Recipe:
    recipe = db.scalar(
        select(Recipe).options(*_recipe_load_options()).where(Recipe.id == recipe_id)
    )
    if recipe is None:
        raise RecipeNotFoundError(f"Recipe {recipe_id} not found")
    return recipe


def list_recipes(
    db: Session,
    *,
    q: str | None = None,
    category: str | None = None,
    favorites_only: bool = False,
) -> list[Recipe]:
    stmt: Select[tuple[Recipe]] = select(Recipe).order_by(Recipe.updated_at.desc())
    if q:
        pattern = f"%{q.strip()}%"
        stmt = stmt.where(
            or_(
                Recipe.title.ilike(pattern),
                Recipe.category.ilike(pattern),
                Recipe.cuisine.ilike(pattern),
            )
        )
    if category:
        stmt = stmt.where(Recipe.category.ilike(category.strip()))
    if favorites_only:
        stmt = stmt.where(Recipe.is_favorite.is_(True))
    return list(db.scalars(stmt).all())


def _get_or_create_ingredient(db: Session, display_name: str) -> Ingredient | None:
    normalized = normalize_ingredient_name(display_name)
    if not normalized:
        return None
    existing = db.scalar(select(Ingredient).where(Ingredient.normalized_name == normalized))
    if existing:
        return existing
    ingredient = Ingredient(name=display_name.strip(), normalized_name=normalized)
    db.add(ingredient)
    db.flush()
    return ingredient


def _apply_children(db: Session, recipe: Recipe, payload: RecipeCreate | RecipeUpdate) -> None:
    recipe.ingredients.clear()
    recipe.steps.clear()
    db.flush()

    for index, item in enumerate(payload.ingredients):
        ingredient = _get_or_create_ingredient(db, item.display_name)
        recipe.ingredients.append(
            RecipeIngredient(
                ingredient_id=ingredient.id if ingredient else None,
                display_name=item.display_name.strip(),
                quantity=item.quantity,
                unit=item.unit,
                notes=item.notes,
                sort_order=item.sort_order if item.sort_order else index,
            )
        )

    for index, step in enumerate(payload.steps):
        recipe.steps.append(
            RecipeStep(
                instruction=step.instruction.strip(),
                sort_order=step.sort_order if step.sort_order else index,
                timer_seconds=step.timer_seconds,
            )
        )


def create_recipe(db: Session, payload: RecipeCreate) -> Recipe:
    recipe = Recipe(
        title=payload.title.strip(),
        description=payload.description,
        servings=payload.servings,
        prep_time_minutes=payload.prep_time_minutes,
        cook_time_minutes=payload.cook_time_minutes,
        difficulty=payload.difficulty,
        category=payload.category,
        cuisine=payload.cuisine,
        source_url=payload.source_url,
        source_name=payload.source_name,
        image_path=payload.image_path,
        rating=payload.rating,
        personal_notes=payload.personal_notes,
        is_favorite=payload.is_favorite,
    )
    db.add(recipe)
    db.flush()
    _apply_children(db, recipe, payload)
    db.commit()
    return get_recipe(db, recipe.id)


def update_recipe(db: Session, recipe_id: int, payload: RecipeUpdate) -> Recipe:
    recipe = get_recipe(db, recipe_id)
    recipe.title = payload.title.strip()
    recipe.description = payload.description
    recipe.servings = payload.servings
    recipe.prep_time_minutes = payload.prep_time_minutes
    recipe.cook_time_minutes = payload.cook_time_minutes
    recipe.difficulty = payload.difficulty
    recipe.category = payload.category
    recipe.cuisine = payload.cuisine
    recipe.source_url = payload.source_url
    recipe.source_name = payload.source_name
    recipe.image_path = payload.image_path
    recipe.rating = payload.rating
    recipe.personal_notes = payload.personal_notes
    recipe.is_favorite = payload.is_favorite
    _apply_children(db, recipe, payload)
    db.commit()
    return get_recipe(db, recipe.id)


def delete_recipe(db: Session, recipe_id: int) -> None:
    recipe = get_recipe(db, recipe_id)
    db.delete(recipe)
    db.commit()


def duplicate_recipe(db: Session, recipe_id: int) -> Recipe:
    original = get_recipe(db, recipe_id)
    payload = RecipeCreate(
        title=f"{original.title} (copia)",
        description=original.description,
        servings=original.servings,
        prep_time_minutes=original.prep_time_minutes,
        cook_time_minutes=original.cook_time_minutes,
        difficulty=original.difficulty,
        category=original.category,
        cuisine=original.cuisine,
        source_url=original.source_url,
        source_name=original.source_name,
        image_path=original.image_path,
        rating=original.rating,
        personal_notes=original.personal_notes,
        is_favorite=False,
        ingredients=[
            RecipeIngredientIn(
                display_name=item.display_name,
                quantity=item.quantity,
                unit=item.unit,
                notes=item.notes,
                sort_order=item.sort_order,
            )
            for item in original.ingredients
        ],
        steps=[
            RecipeStepIn(
                instruction=step.instruction,
                sort_order=step.sort_order,
                timer_seconds=step.timer_seconds,
            )
            for step in original.steps
        ],
    )
    return create_recipe(db, payload)


def set_favorite(db: Session, recipe_id: int, is_favorite: bool) -> Recipe:
    recipe = get_recipe(db, recipe_id)
    recipe.is_favorite = is_favorite
    db.commit()
    return get_recipe(db, recipe.id)


def search_ingredients(db: Session, q: str, *, limit: int = 20) -> list[Ingredient]:
    pattern = f"%{normalize_ingredient_name(q)}%"
    stmt = (
        select(Ingredient)
        .where(Ingredient.normalized_name.ilike(pattern))
        .order_by(Ingredient.name)
        .limit(limit)
    )
    return list(db.scalars(stmt).all())
