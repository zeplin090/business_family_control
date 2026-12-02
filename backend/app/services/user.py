from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User
from app.schemas.user import UserCreate
from app.repositories.user import UserRepository


class UserService:
    def __init__(self, db: AsyncSession):
        self.repository = UserRepository(db)

    async def get_user_by_email(self, email: str) -> User | None:
        return await self.repository.get_user_by_email(email=email)

    async def create_user(self, user_in: UserCreate) -> User:
        return await self.repository.create_user(user_in=user_in)

    async def authenticate_user(self, email: str, password: str) -> User | None:
        return await self.repository.authenticate_user(email=email, password=password)
