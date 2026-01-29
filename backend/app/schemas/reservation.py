from pydantic import BaseModel
from datetime import datetime
from enum import Enum


class ReservationStatus(str, Enum):
    """Reservation status enum."""
    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    EXPIRED = "expired"


class ReservationCreate(BaseModel):
    """Schema for creating a new reservation."""
    item_id: int
    buyer_id: int


class ReservationResponse(BaseModel):
    """Schema for reservation response."""
    id: int
    item_id: int
    buyer_id: int
    status: ReservationStatus
    created_at: datetime
    expires_at: datetime
    
    class Config:
        from_attributes = True


class CancelReservationRequest(BaseModel):
    """Schema for cancel reservation request."""
    user_id: int
