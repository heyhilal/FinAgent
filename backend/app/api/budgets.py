from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.budget import Budget
from app.models.category import Category
from app.models.user import User
from app.schemas.budget import (
    BudgetCreate,
    BudgetUpdate,
    BudgetResponse,
)


router = APIRouter(
    prefix="/budgets",
    tags=["Budgets"]
)


def validate_expense_category(
    db: Session,
    category_id: int,
    user_id: int
):
    """Kategorinin kullanıcıya ait veya varsayılan bir gider kategorisi olduğunu kontrol eder."""

    category = db.scalar(
        select(Category).where(
            Category.id == category_id,
            (
                (Category.user_id == user_id)
                | (
                    Category.is_default.is_(True)
                    & Category.user_id.is_(None)
                )
            )
        )
    )

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found or unavailable."
        )

    if category.type != "expense":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Budgets can only be created for expense categories."
        )

    return category


@router.get("/", response_model=list[BudgetResponse])
def get_budgets(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Kullanıcının bütçelerini listeler."""

    budgets = db.scalars(
        select(Budget)
        .where(Budget.user_id == current_user.id)
        .order_by(Budget.period_start.desc())
    ).all()

    return budgets


@router.post(
    "/",
    response_model=BudgetResponse,
    status_code=status.HTTP_201_CREATED
)
def create_budget(
    budget_data: BudgetCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Yeni bir bütçe oluşturur."""

    validate_expense_category(
        db=db,
        category_id=budget_data.category_id,
        user_id=current_user.id
    )

    existing_budget = db.scalar(
        select(Budget).where(
            Budget.user_id == current_user.id,
            Budget.category_id == budget_data.category_id,
            Budget.period_start == budget_data.period_start
        )
    )

    if existing_budget:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A budget already exists for this category and start date."
        )

    new_budget = Budget(
        user_id=current_user.id,
        category_id=budget_data.category_id,
        amount=budget_data.amount,
        period_start=budget_data.period_start,
        period_end=budget_data.period_end
    )

    db.add(new_budget)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A budget already exists for this category and start date."
        )

    db.refresh(new_budget)

    return new_budget


@router.patch("/{budget_id}", response_model=BudgetResponse)
def update_budget(
    budget_id: int,
    budget_data: BudgetUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Kullanıcının kendi bütçesini günceller."""

    budget = db.scalar(
        select(Budget).where(
            Budget.id == budget_id,
            Budget.user_id == current_user.id
        )
    )

    if budget is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Budget not found."
        )

    update_data = budget_data.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No update data provided."
        )

    new_amount = update_data.get("amount", budget.amount)
    new_period_start = update_data.get(
        "period_start",
        budget.period_start
    )
    new_period_end = update_data.get(
        "period_end",
        budget.period_end
    )

    if (
        new_amount is None
        or new_period_start is None
        or new_period_end is None
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Budget fields cannot be null."
        )

    if new_period_end < new_period_start:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Budget end date cannot be earlier than start date."
        )

    existing_budget = db.scalar(
        select(Budget).where(
            Budget.user_id == current_user.id,
            Budget.category_id == budget.category_id,
            Budget.period_start == new_period_start,
            Budget.id != budget.id
        )
    )

    if existing_budget:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A budget already exists for this category and start date."
        )

    for field, value in update_data.items():
        setattr(budget, field, value)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A budget already exists for this category and start date."
        )

    db.refresh(budget)

    return budget


@router.delete(
    "/{budget_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_budget(
    budget_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Kullanıcının kendi bütçesini siler."""

    budget = db.scalar(
        select(Budget).where(
            Budget.id == budget_id,
            Budget.user_id == current_user.id
        )
    )

    if budget is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Budget not found."
        )

    db.delete(budget)
    db.commit()

    return None
