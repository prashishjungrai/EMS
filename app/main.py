"""Employee Management System — FastAPI Application."""

from fastapi import FastAPI, Response
from loguru import logger

from app.middlewares.cors_middleware import add_cors_middleware
from app.middlewares.error_handler import add_error_handler
from app.middlewares.logging_middleware import add_logging_middleware

# Import routers
from app.routers import auth_router
from app.routers import user_router
from app.routers import admin_router
from app.routers import department_ward_router
from app.routers import employee_router
from app.routers import service_router
from app.routers import level_router
from app.routers import employee_type_router
from app.routers import required_employee_router
from app.routers import dashboard_router


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="Employee Management System",
        description="Role-based Employee Management System with Superadmin and Admin roles",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # Register middlewares
    add_cors_middleware(app)
    add_logging_middleware(app)
    add_error_handler(app)

    # Register routers
    app.include_router(auth_router.router, prefix="/api/v1", tags=["Authentication"])
    app.include_router(user_router.router, prefix="/api/v1", tags=["Users"])
    app.include_router(admin_router.router, prefix="/api/v1", tags=["Admin Management"])
    app.include_router(
        department_ward_router.router, prefix="/api/v1", tags=["Departments & Wards"]
    )
    app.include_router(employee_router.router, prefix="/api/v1", tags=["Employees"])
    app.include_router(service_router.router, prefix="/api/v1", tags=["Services"])
    app.include_router(level_router.router, prefix="/api/v1", tags=["Levels"])
    app.include_router(
        employee_type_router.router, prefix="/api/v1", tags=["Employee Types"]
    )
    app.include_router(
        required_employee_router.router, prefix="/api/v1", tags=["Required Employees"]
    )
    app.include_router(dashboard_router.router, prefix="/api/v1", tags=["Dashboard"])

    @app.get("/", tags=["Health"])
    async def health_check():
        return {"status": "ok", "service": "Employee Management System"}

    @app.get("/favicon.ico", include_in_schema=False)
    async def favicon():
        return Response(status_code=204)

    logger.info("Employee Management System started successfully")

    return app


app = create_app()
