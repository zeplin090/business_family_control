from typing import Generator
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from jose import jwt, JWTError

from app.db.session import SessionLocal
from app.models.user import User
from app.core.config import settings
from app.core.exceptions import UnauthorizedError
from app.schemas.user import TokenPayload
from app.services.user import UserService

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_PREFIX}/auth/login")


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(
        db: Session = Depends(get_db),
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

    user = UserService(db).get_user_by_email(email=token_data.sub)
    if user is None:
        raise UnauthorizedError()
    return user
