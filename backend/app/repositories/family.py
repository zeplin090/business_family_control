from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.family import Family
from app.models.user import User, RoleEnum
from app.schemas.family import FamilyCreate


class FamilyRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_family(
        self, obj_in: FamilyCreate, current_user: User, invite_code: str
    ) -> Family:
        db_family = Family(
            name=obj_in.name,
            invite_code=invite_code
        )
        self.db.add(db_family)
        await self.db.commit()
        await self.db.refresh(db_family)

        current_user.family_id = db_family.id
        current_user.role = RoleEnum.ADMIN
        self.db.add(current_user)
        await self.db.commit()

        stmt = (
            select(Family)
            .options(selectinload(Family.members))
            .where(Family.id == db_family.id)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one()

    async def get_family_by_code(self, invite_code: str) -> Family | None:
        stmt = (
            select(Family)
            .options(selectinload(Family.members))
            .where(Family.invite_code == invite_code)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def join_family(self, family: Family, user: User) -> Family:
        user.family_id = family.id
        user.role = RoleEnum.MEMBER
        self.db.add(user)
        await self.db.commit()

        stmt = (
            select(Family)
            .options(selectinload(Family.members))
            .where(Family.id == family.id)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one()
