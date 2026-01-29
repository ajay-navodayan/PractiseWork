from sqlalchemy.orm import Session
from typing import Optional, List
from app.models.category import Category
from app.schemas.category import CategoryCreate
from app.exceptions import NotFoundException


class CategoryService:
    """Service for category-related business logic."""
    
    @staticmethod
    def get_category(db: Session, category_id: int) -> Category:
        """Get a category by ID."""
        category = db.query(Category).filter(Category.id == category_id).first()
        if not category:
            raise NotFoundException(detail=f"Category with id {category_id} not found")
        return category
    
    @staticmethod
    def list_categories(db: Session, parent_id: Optional[int] = None) -> List[Category]:
        """List categories, optionally filtering by parent."""
        query = db.query(Category)
        if parent_id is not None:
            query = query.filter(Category.parent_id == parent_id)
        return query.all()
    
    @staticmethod
    def list_root_categories(db: Session) -> List[Category]:
        """List top-level categories (no parent)."""
        return db.query(Category).filter(Category.parent_id == None).all()
    
    @staticmethod
    def create_category(db: Session, category_data: CategoryCreate) -> Category:
        """Create a new category."""
        # Validate parent exists if specified
        if category_data.parent_id is not None:
            CategoryService.get_category(db, category_data.parent_id)
        
        category = Category(
            name=category_data.name,
            parent_id=category_data.parent_id
        )
        db.add(category)
        db.commit()
        db.refresh(category)
        return category
    
    @staticmethod
    def delete_category(db: Session, category_id: int) -> None:
        """Delete a category."""
        category = CategoryService.get_category(db, category_id)
        db.delete(category)
        db.commit()
