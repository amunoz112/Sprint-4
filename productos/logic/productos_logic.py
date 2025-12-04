"""
This module contains the logic for the productos app.
Main functions:
- get_productos: Get a list of all productos
- get_producto: Get a single producto by ID
- create_producto: Create a new producto
- update_producto: Update a producto
- delete_producto: Delete a producto
"""

from models.models import Producto, ProductoOut, ProductoCollection
from models.db import get_pool
from fastapi import HTTPException


async def get_productos():
    """
    Get a list of productos
    :return: A list of productos
    """
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch("SELECT id, nombre, descripcion, cantidad FROM productos ORDER BY id")
        productos = [ProductoOut(id=row['id'], nombre=row['nombre'], 
                                descripcion=row['descripcion'], cantidad=row['cantidad']) 
                     for row in rows]
        return ProductoCollection(productos=productos)


async def get_producto(producto_id: int):
    """
    Get a single producto by ID
    :param producto_id: The ID of the producto
    :return: The producto
    """
    pool = await get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT id, nombre, descripcion, cantidad FROM productos WHERE id = $1",
            producto_id
        )
        if row is None:
            raise HTTPException(
                status_code=404, detail=f"Producto with id {producto_id} not found"
            )
        return ProductoOut(id=row['id'], nombre=row['nombre'], 
                          descripcion=row['descripcion'], cantidad=row['cantidad'])


async def create_producto(producto: Producto):
    """
    Insert a new producto record.
    """
    pool = await get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            INSERT INTO productos (nombre, descripcion, cantidad)
            VALUES ($1, $2, $3)
            RETURNING id, nombre, descripcion, cantidad
            """,
            producto.nombre, producto.descripcion, producto.cantidad
        )
        return ProductoOut(id=row['id'], nombre=row['nombre'], 
                          descripcion=row['descripcion'], cantidad=row['cantidad'])


async def update_producto(producto_id: int, producto: Producto):
    """
    Update a producto
    :param producto_id: The ID of the producto
    :param producto: The producto data
    :return: The updated producto
    """
    pool = await get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            UPDATE productos 
            SET nombre = $1, descripcion = $2, cantidad = $3, updated_at = CURRENT_TIMESTAMP
            WHERE id = $4
            RETURNING id, nombre, descripcion, cantidad
            """,
            producto.nombre, producto.descripcion, producto.cantidad, producto_id
        )
        if row is None:
            raise HTTPException(
                status_code=404, detail=f"Producto with id {producto_id} not found"
            )
        return ProductoOut(id=row['id'], nombre=row['nombre'], 
                          descripcion=row['descripcion'], cantidad=row['cantidad'])


async def delete_producto(producto_id: int):
    """
    Delete a producto
    :param producto_id: The ID of the producto
    """
    pool = await get_pool()
    async with pool.acquire() as conn:
        result = await conn.execute(
            "DELETE FROM productos WHERE id = $1",
            producto_id
        )
        if result == "DELETE 0":
            raise HTTPException(
                status_code=404, detail=f"Producto with id {producto_id} not found"
            )

