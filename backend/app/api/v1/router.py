from fastapi import APIRouter

from app.api.v1 import health, ingredients, recipes

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(recipes.router)
api_router.include_router(ingredients.router)
