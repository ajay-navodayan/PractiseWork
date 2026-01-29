from sqlalchemy.orm import Session
from typing import Optional, List
from app.models.item import Item
from app.schemas.item import ItemCreate, ItemUpdate
from app.exceptions import NotFoundException, ConflictException, ForbiddenException
from app.services.user_service import UserService
from app.services.category_service import CategoryService


class ItemService:
    """Service for item-related business logic."""
    
    @staticmethod
    def get_item(db: Session, item_id: int) -> Item:
        """Get an item by ID."""
        item = db.query(Item).filter(Item.id == item_id).first()
        if not item:
            raise NotFoundException(detail=f"Item with id {item_id} not found")
        return item
    
    @staticmethod
    def list_items(
        db: Session,
        category_id: Optional[int] = None,
        status: Optional[str] = None,
        seller_id: Optional[int] = None
    ) -> List[Item]:
        """List items with optional filtering."""
        query = db.query(Item)
        
        if category_id is not None:
            query = query.filter(Item.category_id == category_id)
        if status is not None:
            query = query.filter(Item.status == status)
        if seller_id is not None:
            query = query.filter(Item.seller_id == seller_id)
        
        return query.order_by(Item.created_at.desc()).all()
    
    @staticmethod
    def create_item(db: Session, item_data: ItemCreate) -> Item:
        """Create a new item."""
        # Validate seller exists
        UserService.get_user(db, item_data.seller_id)
        
        # Validate category exists
        CategoryService.get_category(db, item_data.category_id)
        
        item = Item(
            title=item_data.title,
            description=item_data.description,
            price=item_data.price,
            seller_id=item_data.seller_id,
            category_id=item_data.category_id,
            status="available"
        )
        db.add(item)
        db.commit()
        db.refresh(item)
        return item
    
    @staticmethod
    def update_item(db: Session, item_id: int, item_data: ItemUpdate) -> Item:
        """Update an item's details (not status)."""
        item = ItemService.get_item(db, item_id)
        
        # Validate category if being updated
        if item_data.category_id is not None:
            CategoryService.get_category(db, item_data.category_id)
        
        # Update only provided fields
        update_data = item_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(item, field, value)
        
        db.commit()
        db.refresh(item)
        return item
    
    @staticmethod
    def delete_item(db: Session, item_id: int) -> None:
        """Delete an item."""
        item = ItemService.get_item(db, item_id)
        
        # Cannot delete if reserved
        if item.status == "reserved":
            raise ConflictException(detail="Cannot delete item with active reservation")
        
        db.delete(item)
        db.commit()
    
    @staticmethod
    def mark_as_sold(db: Session, item_id: int, seller_id: int) -> Item:
        """Mark an item as sold (seller confirms sale)."""
        item = ItemService.get_item(db, item_id)
        
        # Verify requester is the seller
        if item.seller_id != seller_id:
            raise ForbiddenException(detail="Only the seller can mark item as sold")
        
        # Can only mark as sold if reserved
        if item.status != "reserved":
            raise ConflictException(detail=f"Cannot mark item as sold: current status is '{item.status}'")
        
        # Update item status
        item.status = "sold"
        
        # Also complete the reservation
        if item.reservation:
            item.reservation.status = "completed"
        
        db.commit()
        db.refresh(item)
        return item
