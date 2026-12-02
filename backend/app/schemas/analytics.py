from pydantic import BaseModel, Field
from decimal import Decimal
from datetime import date

class CategoryData(BaseModel):
    category_name: str = Field(..., description="Название категории")
    amount: Decimal = Field(..., description="Суммарное значение за период")


class MonthlyAnalyticsResponse(BaseModel):
    total_income: Decimal = Field(..., description="Общий доход за месяц")
    total_expense: Decimal = Field(..., description="Общий расход за месяц")
    income_by_category: list[CategoryData] = Field(..., description="Данные для круговой диаграммы доходов")
    expense_by_category: list[CategoryData] = Field(..., description="Данные для круговой диаграммы расходов")

class TransactionDetailItem(BaseModel):
    id: int
    amount: Decimal
    type: str
    date: date
    comment: str | None
    author_name: str
    category_name: str