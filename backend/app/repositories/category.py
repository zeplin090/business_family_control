from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryUpdate


class CategoryRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_categories(self, family_id: int) -> list[Category]:
        stmt = select(Category).where(Category.family_id == family_id)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_category_by_id(self, category_id: int, family_id: int) -> Category | None:
        stmt = select(Category).where(Category.id == category_id, Category.family_id == family_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def create_category(self, obj_in: CategoryCreate, family_id: int) -> Category:
        db_obj = Category(
            name=obj_in.name,
            type=obj_in.type,
            monthly_limit=obj_in.monthly_limit,
            family_id=family_id
        )
        self.db.add(db_obj)
        await self.db.commit()
        await self.db.refresh(db_obj)
        return db_obj

    async def update_category(self, db_obj: Category, obj_in: CategoryUpdate) -> Category:
        update_data = obj_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_obj, field, value)

        self.db.add(db_obj)
        await self.db.commit()
        await self.db.refresh(db_obj)
        return db_obj

    async def delete_category(self, db_obj: Category) -> None:
        try:
            await self.db.delete(db_obj)
            await self.db.commit()
        except IntegrityError:
            await self.db.rollback()
            raise ValueError("category_in_use")
