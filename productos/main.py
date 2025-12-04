import uvicorn
from fastapi import FastAPI
import views
from models import db


def create_app():
    app = FastAPI(
        docs_url="/productos/docs",
        openapi_url="/productos/openapi.json",
        redoc_url=None,
    )

    @app.on_event("startup")
    async def on_startup():
        try:
            await db.set_productos_db()
        except Exception as e:
            print(f"Error during startup: {e}")
            import traceback
            traceback.print_exc()
            raise

    @app.on_event("shutdown")
    async def on_shutdown():
        await db.close_pool()

    app.include_router(views.router, prefix=views.API_PREFIX)

    return app


if __name__ == "__main__":
    import os
    app = create_app()
    # Use environment variable for port, default to 8080
    port = int(os.environ.get("PRODUCTOS_SERVICE_PORT", "8080"))
    # Don't use workers in main - run single process
    uvicorn.run(app, host="0.0.0.0", port=port)
