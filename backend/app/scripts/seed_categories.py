
from sqlalchemy import func, select

from app.core.database import SessionLocal
from app.models.category import Category


DEFAULT_CATEGORIES = [
    # Income categories
    ("Salary", "income"),
    ("Freelance", "income"),
    ("Other Income", "income"),

    # Expense categories
    ("Food", "expense"),
    ("Transportation", "expense"),
    ("Rent", "expense"),
    ("Bills", "expense"),
    ("Shopping", "expense"),
    ("Health", "expense"),
    ("Entertainment", "expense"),
    ("Other Expenses", "expense"),
]


def seed_categories():
    db = SessionLocal()

    try:
        added_count = 0

        for name, category_type in DEFAULT_CATEGORIES:
            existing_category = db.scalar(
                select(Category).where(
                    Category.user_id.is_(None),
                    Category.is_default.is_(True),
                    Category.type == category_type,
                    func.lower(Category.name) == name.lower()
                )
            )

            if existing_category:
                continue

            new_category = Category(
                name=name,
                type=category_type,
                user_id=None,
                is_default=True
            )

            db.add(new_category)
            added_count += 1

        db.commit()

        print(f"{added_count} default categories added successfully.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_categories()
