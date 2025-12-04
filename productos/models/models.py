# Models for the productos microservice

from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional


class Producto(BaseModel):
    nombre: str = Field(...)
    descripcion: str = Field(...)
    cantidad: int = Field(...)
    model_config = ConfigDict(
        populate_by_name=True,
        json_schema_extra={
            "example": {
                "nombre": "Producto Ejemplo",
                "descripcion": "Descripción del producto",
                "cantidad": 100,
            }
        },
    )


class ProductoOut(Producto):
    id: int = Field(...)
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "nombre": "Producto Ejemplo",
                "descripcion": "Descripción del producto",
                "cantidad": 100,
            }
        },
    )


class ProductoCollection(BaseModel):
    # A collection of productos
    productos: List[ProductoOut] = Field(...)
