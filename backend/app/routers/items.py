from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.schemas.item import ItemCreate, ItemUpdate, ItemResponse, MarkSoldRequest
from app.services.item_service import ItemService

router = APIRouter(prefix="/items", tags=["items"])


@router.get("/", response_model=List[ItemResponse])
def list_items(
    category_id: Optional[int] = Query(None, description="Filter by category"),
    status: Optional[str] = Query(None, description="Filter by status (available, reserved, sold)"),
    seller_id: Optional[int] = Query(None, description="Filter by seller"),
    db: Session = Depends(get_db)
):
    """List all items with optional filtering."""
    return ItemService.list_items(db, category_id, status, seller_id)


@router.get("/{item_id}", response_model=ItemResponse)
def get_item(item_id: int, db: Session = Depends(get_db)):
    """Get an item by ID."""
    return ItemService.get_item(db, item_id)


@router.post("/", response_model=ItemResponse, status_code=201)
def create_item(item_data: ItemCreate, db: Session = Depends(get_db)):
    """Create a new item listing."""
    return ItemService.create_item(db, item_data)


@router.patch("/{item_id}", response_model=ItemResponse)
def update_item(item_id: int, item_data: ItemUpdate, db: Session = Depends(get_db)):
    """Update an item's details (not status)."""
    return ItemService.update_item(db, item_id, item_data)


@router.delete("/{item_id}", status_code=204)
def delete_item(item_id: int, db: Session = Depends(get_db)):
    """Delete an item."""
    ItemService.delete_item(db, item_id)
    return None


@router.post("/{item_id}/sold", response_model=ItemResponse)
def mark_item_sold(item_id: int, request: MarkSoldRequest, db: Session = Depends(get_db)):
    """Mark an item as sold (seller confirms sale)."""
    return ItemService.mark_as_sold(db, item_id, request.seller_id)
