from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db, get_current_user
from app.core.exceptions import NotInFamilyError, CategoryNotFoundError, ForbiddenError
from app.models.user import User, RoleEnum
from app.schemas.category import CategoryCreate, CategoryUpdate, CategoryResponse
from app.services.category import CategoryService

router = APIRouter(prefix="/categories", tags=["Categories & Budgeting"])


@router.get("/", response_model=list[CategoryResponse])
async def read_categories(
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    service = CategoryService(db)
    if not current_user.family_id:
        return []
    return await service.get_categories(family_id=current_user.family_id)


@router.post("/", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_category(
        category_in: CategoryCreate,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    service = CategoryService(db)
    if not current_user.family_id:
        raise NotInFamilyError()

    return await service.create_category(obj_in=category_in, family_id=current_user.family_id)


@router.patch("/{category_id}", response_model=CategoryResponse)
async def update_category(
        category_id: int,
        category_in: CategoryUpdate,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    service = CategoryService(db)
    if not current_user.family_id:
        raise NotInFamilyError()

    category = await service.get_category_by_id(category_id, current_user.family_id)
    if not category:
        raise CategoryNotFoundError()

    if category_in.monthly_limit is not None and current_user.role != RoleEnum.ADMIN:
        raise ForbiddenError(detail="Только администратор семьи может устанавливать лимиты бюджета")

    return await service.update_category(category, category_in)


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(
        category_id: int,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user),
):
    """
    Удалить категорию по ID.

    Требования:
    - Пользователь должен состоять в семье.
    - Пользователь должен иметь роль ADMIN.

    Возвращает 204 No Content при успехе.
    """
    service = CategoryService(db)
    if not current_user.family_id:
        raise NotInFamilyError()

    category = await service.get_category_by_id(category_id, current_user.family_id)
    if not category:
        raise CategoryNotFoundError()

    if current_user.role != RoleEnum.ADMIN:
        raise ForbiddenError(detail="Только администратор может удалять категории")

    await service.delete_category(category)
    return None
