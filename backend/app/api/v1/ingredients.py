from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.recipe import IngredientOut
from app.services.recipes import service as recipes_service

router = APIRouter(prefix="/ingredients", tags=["ingredients"])


@router.get("/search", response_model=list[IngredientOut])
def search_ingredients(
    q: str = Query(min_length=1),
    db: Session = Depends(get_db),
) -> list[IngredientOut]:
    rows = recipes_service.search_ingredients(db, q)
    return [IngredientOut.model_validate(row) for row in rows]
