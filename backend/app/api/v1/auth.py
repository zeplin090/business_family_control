from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import timedelta

from app.api.dependencies import get_db, get_current_user
from app.core.config import settings
from app.core.exceptions import UserAlreadyExistsError, InvalidCredentialsError
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse, Token
from app.services.user import UserService
from app.core.security import create_access_token

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_in: UserCreate, db: AsyncSession = Depends(get_db)):
    service = UserService(db)
    user = await service.get_user_by_email(email=user_in.email)
    if user:
        raise UserAlreadyExistsError()
    return await service.create_user(user_in=user_in)


@router.post("/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    user = await UserService(db).authenticate_user(email=form_data.username, password=form_data.password)
    if not user:
        raise InvalidCredentialsError()

    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me", response_model=UserResponse)
async def read_users_me(current_user: User = Depends(get_current_user)):
    return current_user
