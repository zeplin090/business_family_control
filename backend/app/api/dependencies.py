from collections.abc import AsyncGenerator
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from jose import jwt, JWTError

from app.db.session import AsyncSessionLocal
from app.models.user import User
from app.core.config import settings
from app.core.exceptions import UnauthorizedError
from app.schemas.user import TokenPayload
from app.services.user import UserService

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_PREFIX}/auth/login")


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as db:
        yield db


async def get_current_user(
        db: AsyncSession = Depends(get_db),
        token: str = Depends(oauth2_scheme)
) -> User:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise UnauthorizedError()
        token_data = TokenPayload(sub=email)
    except JWTError:
        raise UnauthorizedError()

    user = await UserService(db).get_user_by_email(email=token_data.sub)
    if user is None:
        raise UnauthorizedError()
    return user
