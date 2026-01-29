from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from decimal import Decimal
from enum import Enum


class ItemStatus(str, Enum):
    """Item status enum."""
    AVAILABLE = "available"
    RESERVED = "reserved"
    SOLD = "sold"


class ItemBase(BaseModel):
    """Base item schema with common fields."""
    title: str = Field(..., max_length=200)
    description: Optional[str] = None
    price: Decimal = Field(..., ge=0, decimal_places=2)
    category_id: int


class ItemCreate(ItemBase):
    """Schema for creating a new item."""
    seller_id: int


class ItemUpdate(BaseModel):
    """Schema for updating an item (all fields optional)."""
    title: Optional[str] = Field(None, max_length=200)
    description: Optional[str] = None
    price: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    category_id: Optional[int] = None


class ItemResponse(ItemBase):
    """Schema for item response."""
    id: int
    status: ItemStatus
    seller_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class MarkSoldRequest(BaseModel):
    """Schema for mark as sold request."""
    seller_id: int
