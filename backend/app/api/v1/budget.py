from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date

from app.api.dependencies import get_db, get_current_user
from app.core.exceptions import NotInFamilyError
from app.models.user import User
from app.schemas.budget import BudgetProgressResponse
from app.services.budget import BudgetService

router = APIRouter(prefix="/budget", tags=["Categories & Budgeting"])


@router.get("/progress", response_model=BudgetProgressResponse)
async def get_budget_progress(
        year: int = Query(default_factory=lambda: date.today().year, description="Год"),
        month: int = Query(default_factory=lambda: date.today().month, ge=1, le=12, description="Месяц (1-12)"),
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    if not current_user.family_id:
        raise NotInFamilyError()

    return await BudgetService(db).get_budget_progress(current_user.family_id, year, month)
