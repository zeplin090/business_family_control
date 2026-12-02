from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import CategoryInUseError
from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryUpdate
from app.repositories.category import CategoryRepository


class CategoryService:
    def __init__(self, db: AsyncSession):
        self.repository = CategoryRepository(db)

    async def get_categories(self, family_id: int) -> list[Category]:
        return await self.repository.get_categories(family_id=family_id)

    async def get_category_by_id(self, category_id: int, family_id: int) -> Category | None:
        return await self.repository.get_category_by_id(
            category_id=category_id,
            family_id=family_id
        )

    async def create_category(self, obj_in: CategoryCreate, family_id: int) -> Category:
        return await self.repository.create_category(obj_in=obj_in, family_id=family_id)

    async def update_category(self, db_obj: Category, obj_in: CategoryUpdate) -> Category:
        return await self.repository.update_category(db_obj=db_obj, obj_in=obj_in)

    async def delete_category(self, db_obj: Category) -> None:
        try:
            await self.repository.delete_category(db_obj)
        except ValueError as e:
            if str(e) == "category_in_use":
                raise CategoryInUseError()
            raise e

