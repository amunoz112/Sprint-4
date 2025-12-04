from fastapi import APIRouter, status, Body
import logic.productos_logic as productos_service
from models.models import Producto, ProductoOut, ProductoCollection

router = APIRouter()
ENDPOINT_NAME = "/productos"


@router.get(
    "/",
    response_description="List all productos",
    response_model=ProductoCollection,
    status_code=status.HTTP_200_OK,
)
async def get_productos():
    return await productos_service.get_productos()


@router.get(
    "/{producto_id}",
    response_description="Get a single producto by its ID",
    response_model=ProductoOut,
    status_code=status.HTTP_200_OK,
)
async def get_producto(producto_id: int):
    return await productos_service.get_producto(producto_id)


@router.post(
    "/",
    response_description="Create a new producto",
    response_model=ProductoOut,
    status_code=status.HTTP_201_CREATED,
)
async def create_producto(producto: Producto = Body(...)):
    return await productos_service.create_producto(producto)


@router.put(
    "/{producto_id}",
    response_description="Update a producto",
    response_model=ProductoOut,
    status_code=status.HTTP_200_OK,
)
async def update_producto(producto_id: int, producto: Producto = Body(...)):
    return await productos_service.update_producto(producto_id, producto)


@router.delete(
    "/{producto_id}",
    response_description="Delete a producto",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_producto(producto_id: int):
    await productos_service.delete_producto(producto_id)
    return None

