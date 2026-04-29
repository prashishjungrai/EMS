"""Level service — business logic for levels master data."""

from sqlalchemy.ext.asyncio import AsyncSession
from app.core.exceptions import ConflictException, NotFoundException
from app.models.level import Level
from app.repositories.level_repository import LevelRepository
from app.schemas.level_schema import LevelCreate, LevelUpdate, LevelResponse, LevelListResponse


class LevelService:
    def __init__(self, db: AsyncSession):
        self.repo = LevelRepository(db)

    def _to_response(self, l: Level) -> LevelResponse:
        return LevelResponse(
            id=l.id, name=l.name, description=l.description,
            rank_order=l.rank_order, is_active=l.is_active,
            created_at=l.created_at, updated_at=l.updated_at,
        )

    async def create(self, data: LevelCreate) -> LevelResponse:
        existing = await self.repo.get_by_name(data.name)
        if existing:
            raise ConflictException(detail=f"Level '{data.name}' already exists")
        level = Level(name=data.name, description=data.description, rank_order=data.rank_order)
        level = await self.repo.create(level)
        return self._to_response(level)

    async def get_all(self) -> LevelListResponse:
        levels = await self.repo.get_all()
        return LevelListResponse(levels=[self._to_response(l) for l in levels], total=len(levels))

    async def get_by_id(self, level_id: int) -> LevelResponse:
        level = await self.repo.get_by_id(level_id)
        if not level:
            raise NotFoundException(detail="Level not found")
        return self._to_response(level)

    async def update(self, level_id: int, data: LevelUpdate) -> LevelResponse:
        level = await self.repo.get_by_id(level_id)
        if not level:
            raise NotFoundException(detail="Level not found")
        if data.name is not None and data.name != level.name:
            existing = await self.repo.get_by_name(data.name)
            if existing:
                raise ConflictException(detail=f"Level '{data.name}' already exists")
            level.name = data.name
        if data.description is not None:
            level.description = data.description
        if data.rank_order is not None:
            level.rank_order = data.rank_order
        if data.is_active is not None:
            level.is_active = data.is_active
        level = await self.repo.update(level)
        return self._to_response(level)

    async def delete(self, level_id: int) -> dict:
        level = await self.repo.get_by_id(level_id)
        if not level:
            raise NotFoundException(detail="Level not found")
        await self.repo.delete(level)
        return {"message": f"Level '{level.name}' has been deactivated"}
