from fastapi import APIRouter

from app.api.v1 import assistant, health, ingredients, music, recipes, shopping

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(recipes.router)
api_router.include_router(ingredients.router)
api_router.include_router(shopping.router)
api_router.include_router(music.router)
api_router.include_router(assistant.router)
