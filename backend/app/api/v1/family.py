from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db, get_current_user
from app.core.exceptions import AlreadyInFamilyError, FamilyNotFoundError, NotFoundError
from app.models.user import User
from app.schemas.family import FamilyCreate, FamilyJoin, FamilyResponse
from app.services.family import FamilyService

router = APIRouter(prefix="/family", tags=["Family"])


@router.post("/", response_model=FamilyResponse, status_code=status.HTTP_201_CREATED)
async def create_new_family(
        family_in: FamilyCreate,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    service = FamilyService(db=db)
    if current_user.family_id:
        raise AlreadyInFamilyError()
    return await service.create_family(obj_in=family_in, current_user=current_user)



@router.post("/join", response_model=FamilyResponse, status_code=status.HTTP_200_OK)
async def join_existing_family(
        join_in: FamilyJoin,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    service = FamilyService(db=db)
    if current_user.family_id:
        raise AlreadyInFamilyError()


    family = await service.get_family_by_code(invite_code=join_in.invite_code)

    if not family:
        raise FamilyNotFoundError()

    return await service.join_family(family=family, user=current_user)



@router.get("/me", response_model=FamilyResponse)
async def get_my_family(
        current_user: User = Depends(get_current_user)
):
    if not current_user.family_id or not current_user.family:
        raise NotFoundError(detail="Вы не состоите в семейной группе")
    return current_user.family

