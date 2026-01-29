from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.schemas.reservation import ReservationCreate, ReservationResponse, CancelReservationRequest
from app.services.reservation_service import ReservationService

router = APIRouter(prefix="/reservations", tags=["reservations"])


@router.get("/", response_model=List[ReservationResponse])
def list_reservations(
    item_id: Optional[int] = Query(None, description="Filter by item"),
    buyer_id: Optional[int] = Query(None, description="Filter by buyer"),
    status: Optional[str] = Query(None, description="Filter by status (active, completed, cancelled, expired)"),
    db: Session = Depends(get_db)
):
    """List reservations with optional filtering."""
    return ReservationService.list_reservations(db, item_id, buyer_id, status)


@router.get("/{reservation_id}", response_model=ReservationResponse)
def get_reservation(reservation_id: int, db: Session = Depends(get_db)):
    """Get a reservation by ID."""
    return ReservationService.get_reservation(db, reservation_id)


@router.post("/", response_model=ReservationResponse, status_code=201)
def create_reservation(reservation_data: ReservationCreate, db: Session = Depends(get_db)):
    """Create a new reservation."""
    return ReservationService.create_reservation(db, reservation_data)


@router.post("/{reservation_id}/cancel", response_model=ReservationResponse)
def cancel_reservation(
    reservation_id: int,
    request: CancelReservationRequest,
    db: Session = Depends(get_db)
):
    """Cancel an active reservation."""
    return ReservationService.cancel_reservation(db, reservation_id, request.user_id)
