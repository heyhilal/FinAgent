
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.category import Category
from app.models.user import User
from app.schemas.category import (
    CategoryCreate,
    CategoryUpdate,
    CategoryResponse
)


router = APIRouter(
    prefix="/categories",
    tags=["Categories"]
)


@router.get("/", response_model=list[CategoryResponse])
def get_categories(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Varsayılan ve kullanıcıya ait kategorileri listeler."""

    categories = db.scalars(
        select(Category).where(
            (Category.user_id == current_user.id)
            | (Category.is_default == True)
        ).order_by(Category.type, Category.name)
    ).all()

    return categories


@router.post(
    "/",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED
)
def create_category(
    category_data: CategoryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Kullanıcıya özel yeni bir kategori oluşturur."""

    existing_category = db.scalar(
        select(Category).where(
            Category.user_id == current_user.id,
            Category.type == category_data.type,
            func.lower(Category.name) == category_data.name.lower()
        )
    )

    if existing_category:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This category already exists."
        )

    new_category = Category(
        name=category_data.name,
        type=category_data.type,
        user_id=current_user.id,
        is_default=False
    )

    db.add(new_category)
    db.commit()
    db.refresh(new_category)

    return new_category


@router.patch("/{category_id}", response_model=CategoryResponse)
def update_category(
    category_id: int,
    category_data: CategoryUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Kullanıcının kendi kategorisinin adını günceller."""

    category = db.scalar(
        select(Category).where(
            Category.id == category_id,
            Category.user_id == current_user.id
        )
    )

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found or cannot be modified."
        )

    update_data = category_data.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No update data provided."
        )

    if update_data.get("name") is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Category name cannot be empty."
        )

    new_name = update_data["name"]

    existing_category = db.scalar(
        select(Category).where(
            Category.user_id == current_user.id,
            Category.type == category.type,
            Category.id != category.id,
            func.lower(Category.name) == new_name.lower()
        )
    )

    if existing_category:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A category with this name already exists."
        )

    category.name = new_name

    db.commit()
    db.refresh(category)

    return category


@router.delete(
    "/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_category(
    category_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Kullanıcının kendi kategorisini siler."""

    category = db.scalar(
        select(Category).where(
            Category.id == category_id,
            Category.user_id == current_user.id
        )
    )

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found or cannot be deleted."
        )

    db.delete(category)
    db.commit()

    return None
