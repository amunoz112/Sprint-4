"""
Remote Procedure Call client for Productos service
"""
import os
import requests
from typing import Optional, Dict, Any


PRODUCTOS_PATH = "http://" + os.environ.get("PRODUCTOS_HOST", "10.128.0.84") + ":" + os.environ.get("PRODUCTOS_PORT", "8080") + "/api/productos"


def get_producto(producto_id: int) -> Optional[Dict[str, Any]]:
    """
    Get a producto by ID from the productos service
    :param producto_id: The ID of the producto
    :return: Producto data or None if not found
    """
    try:
        response = requests.get(f"{PRODUCTOS_PATH}/{producto_id}", timeout=5)
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        print(f"Error fetching producto {producto_id}: {str(e)}")
        return None


def get_productos() -> list:
    """
    Get all productos from the productos service
    :return: List of productos
    """
    try:
        response = requests.get(f"{PRODUCTOS_PATH}/", timeout=5)
        if response.status_code == 200:
            data = response.json()
            return data.get("productos", [])
        return []
    except Exception as e:
        print(f"Error fetching productos: {str(e)}")
        return []

