"""Level repository — database operations for the Level model."""

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.level import Level


class LevelRepository:
    """Handles all database operations for levels."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, level_id: int) -> Level | None:
        result = await self.db.execute(select(Level).where(Level.id == level_id))
        return result.scalar_one_or_none()

    async def get_by_name(self, name: str) -> Level | None:
        result = await self.db.execute(select(Level).where(Level.name == name))
        return result.scalar_one_or_none()

    async def get_all(self) -> list[Level]:
        result = await self.db.execute(select(Level).order_by(Level.rank_order, Level.name))
        return list(result.scalars().all())

    async def create(self, level: Level) -> Level:
        self.db.add(level)
        await self.db.flush()
        await self.db.refresh(level)
        return level

    async def update(self, level: Level) -> Level:
        await self.db.flush()
        await self.db.refresh(level)
        return level

    async def delete(self, level: Level) -> None:
        await self.db.delete(level)
        await self.db.flush()

    async def get_total_count(self) -> int:
        result = await self.db.execute(select(func.count(Level.id)))
        return result.scalar_one()
