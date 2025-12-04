import os
import asyncpg
from typing import Optional

# Database connection pool
_pool: Optional[asyncpg.Pool] = None


async def get_pool() -> asyncpg.Pool:
    """Get or create database connection pool"""
    global _pool
    if _pool is None:
        _pool = await asyncpg.create_pool(
            host=os.getenv("PRODUCTOS_DB_HOST", "localhost"),
            port=int(os.getenv("PRODUCTOS_DB_PORT", "5432")),
            user=os.getenv("PRODUCTOS_DB_USER", "productos_user"),
            password=os.getenv("PRODUCTOS_DB_PASSWD", "isis2503"),
            database=os.getenv("PRODUCTOS_DB", "productos_db"),
            min_size=1,
            max_size=10,
        )
    return _pool


async def close_pool():
    """Close database connection pool"""
    global _pool
    if _pool:
        await _pool.close()
        _pool = None


async def set_productos_db():
    """Initialize database tables"""
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS productos (
                id SERIAL PRIMARY KEY,
                nombre VARCHAR(255) NOT NULL,
                descripcion TEXT,
                cantidad INTEGER NOT NULL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        # Create index on nombre for faster lookups
        await conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_productos_nombre 
            ON productos(nombre)
        """)
