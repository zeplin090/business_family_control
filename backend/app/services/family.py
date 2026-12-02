import secrets
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.family import Family
from app.models.user import User
from app.schemas.family import FamilyCreate
from app.repositories.family import FamilyRepository


def generate_invite_code() -> str:
    return secrets.token_urlsafe(8)


class FamilyService:
    def __init__(self, db: AsyncSession):
        self.repository = FamilyRepository(db)

    async def create_family(self, obj_in: FamilyCreate, current_user: User) -> Family:
        return await self.repository.create_family(
            obj_in=obj_in,
            current_user=current_user,
            invite_code=generate_invite_code()
        )

    async def get_family_by_code(self, invite_code: str) -> Family | None:
        return await self.repository.get_family_by_code(invite_code=invite_code)

    async def join_family(self, family: Family, user: User) -> Family:
        return await self.repository.join_family(family=family, user=user)
