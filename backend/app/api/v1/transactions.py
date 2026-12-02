from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db, get_current_user
from app.core.exceptions import NotInFamilyError, TransactionNotFoundError
from app.models.user import User
from app.schemas.transaction import (
    TransactionCreate,
    TransactionCreateResult,
    TransactionResponse,
    TransactionUpdate,
)
from app.services.budget import BudgetService
from app.services.transaction import TransactionService

router = APIRouter(prefix="/transactions", tags=["Transactions"])


@router.post("/", response_model=TransactionCreateResult, status_code=status.HTTP_201_CREATED)
async def create_transaction(
        transaction_in: TransactionCreate,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    if not current_user.family_id:
        raise NotInFamilyError(detail="Пользователь не состоит в семье")

    service_budget = BudgetService(db)
    warning_message = await service_budget.check_category_limit(
        category_id=transaction_in.category_id,
        family_id=current_user.family_id,
        new_amount=transaction_in.amount,
        transaction_date=transaction_in.date
    )

    service_transaction = TransactionService(db)
    transaction = await service_transaction.create_transaction(
        obj_in=transaction_in,
        user_id=current_user.id,
        family_id=current_user.family_id
    )

    return TransactionCreateResult(
        transaction=transaction,
        limit_warning=warning_message
    )


@router.get("/", response_model=list[TransactionResponse])
async def read_transactions(
        skip: int = 0,
        limit: int = 100,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    if not current_user.family_id:
        return []
    return await TransactionService(db).get_transactions(
        family_id=current_user.family_id,
        skip=skip,
        limit=limit
    )


@router.get("/{transaction_id}", response_model=TransactionResponse)
async def read_transaction(
        transaction_id: int,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    transaction = await TransactionService(db).get_transaction_by_id(transaction_id, current_user.family_id)
    if not transaction:
        raise TransactionNotFoundError()
    return transaction


@router.patch("/{transaction_id}", response_model=TransactionResponse)
async def update_transaction(
        transaction_id: int,
        transaction_in: TransactionUpdate,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    service = TransactionService(db)
    transaction = await service.get_transaction_by_id(transaction_id, current_user.family_id)
    if not transaction:
        raise TransactionNotFoundError()

    return await service.update_transaction(db_obj=transaction, obj_in=transaction_in)


@router.delete("/{transaction_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_transaction(
        transaction_id: int,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    service = TransactionService(db)
    transaction = await service.get_transaction_by_id(transaction_id, current_user.family_id)
    if not transaction:
        raise TransactionNotFoundError()

    await service.delete_transaction(transaction)
    return None
