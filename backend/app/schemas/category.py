
from pydantic import BaseModel, ConfigDict, Field


class CategoryBase(BaseModel):
    name: str = Field(
        min_length=2,
        max_length=100,
        description="Category name"
    )

    type: str = Field(
        pattern="^(income|expense)$",
        description="Category type: income or expense"
    )


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )


class CategoryResponse(CategoryBase):
    id: int
    user_id: int | None
    is_default: bool

    model_config = ConfigDict(from_attributes=True)
