from fastapi import APIRouter

from views import productos_view

API_PREFIX = "/api"
router = APIRouter()

router.include_router(productos_view.router, prefix=productos_view.ENDPOINT_NAME)
