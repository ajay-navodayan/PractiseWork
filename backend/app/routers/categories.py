from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.schemas.category import CategoryCreate, CategoryResponse
from app.services.category_service import CategoryService

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("/", response_model=List[CategoryResponse])
def list_categories(
    parent_id: Optional[int] = Query(None, description="Filter by parent category"),
    db: Session = Depends(get_db)
):
    """List all categories, optionally filtered by parent."""
    return CategoryService.list_categories(db, parent_id)


@router.get("/root", response_model=List[CategoryResponse])
def list_root_categories(db: Session = Depends(get_db)):
    """List top-level categories (no parent)."""
    return CategoryService.list_root_categories(db)


@router.get("/{category_id}", response_model=CategoryResponse)
def get_category(category_id: int, db: Session = Depends(get_db)):
    """Get a category by ID."""
    return CategoryService.get_category(db, category_id)


@router.post("/", response_model=CategoryResponse, status_code=201)
def create_category(category_data: CategoryCreate, db: Session = Depends(get_db)):
    """Create a new category."""
    return CategoryService.create_category(db, category_data)


@router.delete("/{category_id}", status_code=204)
def delete_category(category_id: int, db: Session = Depends(get_db)):
    """Delete a category."""
    CategoryService.delete_category(db, category_id)
    return None
