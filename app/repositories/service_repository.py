"""Service repository — database operations for the Service model."""

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.service import Service


class ServiceRepository:
    """Handles all database operations for services."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, service_id: int) -> Service | None:
        result = await self.db.execute(select(Service).where(Service.id == service_id))
        return result.scalar_one_or_none()

    async def get_by_name(self, name: str) -> Service | None:
        result = await self.db.execute(select(Service).where(Service.name == name))
        return result.scalar_one_or_none()

    async def get_all(self) -> list[Service]:
        result = await self.db.execute(select(Service).order_by(Service.name))
        return list(result.scalars().all())

    async def create(self, service: Service) -> Service:
        self.db.add(service)
        await self.db.flush()
        await self.db.refresh(service)
        return service

    async def update(self, service: Service) -> Service:
        await self.db.flush()
        await self.db.refresh(service)
        return service

    async def delete(self, service: Service) -> None:
        await self.db.delete(service)
        await self.db.flush()

    async def get_total_count(self) -> int:
        result = await self.db.execute(select(func.count(Service.id)))
        return result.scalar_one()
