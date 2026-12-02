from datetime import date
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.category import Category, TransactionType
from app.models.transaction import Transaction


class BudgetRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_category(self, category_id: int, family_id: int) -> Category | None:
        stmt_cat = select(Category).where(Category.id == category_id, Category.family_id == family_id)
        result = await self.db.execute(stmt_cat)
        return result.scalar_one_or_none()

    async def get_spent_value(
        self,
        category_id: int,
        family_id: int,
        start_date: date,
        end_date: date,
    ) -> Decimal:
        stmt_sum = select(func.sum(Transaction.amount)).where(
            Transaction.category_id == category_id,
            Transaction.family_id == family_id,
            Transaction.date >= start_date,
            Transaction.date <= end_date,
        )
        result = await self.db.execute(stmt_sum)
        return result.scalar() or Decimal("0.0")

    async def get_budget_utilization_data(self, family_id: int, start_date: date, end_date: date):
        stmt = (
            select(
                Category.id,
                Category.name,
                Category.monthly_limit,
                func.sum(Transaction.amount).label("total_spent"),
            )
            .outerjoin(
                Transaction,
                (Transaction.category_id == Category.id)
                & (Transaction.date >= start_date)
                & (Transaction.date <= end_date)
                & (Transaction.family_id == family_id),
            )
            .where(
                Category.family_id == family_id,
                Category.type == TransactionType.EXPENSE,
                Category.monthly_limit.is_not(None),
            )
            .group_by(Category.id)
        )
        result = await self.db.execute(stmt)
        return result.all()
