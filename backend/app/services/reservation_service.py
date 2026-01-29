from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime, timedelta
from app.models.reservation import Reservation
from app.models.item import Item
from app.schemas.reservation import ReservationCreate
from app.exceptions import NotFoundException, ConflictException, BadRequestException, ForbiddenException
from app.services.user_service import UserService
from app.services.item_service import ItemService
from app.config import get_settings


class ReservationService:
    """
    Service for reservation-related business logic.
    
    ISOLATED: All reservation logic is contained here to prevent
    leaking into other services.
    """
    
    @staticmethod
    def get_reservation(db: Session, reservation_id: int) -> Reservation:
        """Get a reservation by ID."""
        reservation = db.query(Reservation).filter(Reservation.id == reservation_id).first()
        if not reservation:
            raise NotFoundException(detail=f"Reservation with id {reservation_id} not found")
        
        # Check and expire if needed
        ReservationService._check_and_expire_if_needed(db, reservation)
        
        return reservation
    
    @staticmethod
    def list_reservations(
        db: Session,
        item_id: Optional[int] = None,
        buyer_id: Optional[int] = None,
        status: Optional[str] = None
    ) -> List[Reservation]:
        """List reservations with optional filtering."""
        # First, expire any stale reservations
        ReservationService.expire_reservations(db)
        
        query = db.query(Reservation)
        
        if item_id is not None:
            query = query.filter(Reservation.item_id == item_id)
        if buyer_id is not None:
            query = query.filter(Reservation.buyer_id == buyer_id)
        if status is not None:
            query = query.filter(Reservation.status == status)
        
        return query.order_by(Reservation.created_at.desc()).all()
    
    @staticmethod
    def create_reservation(db: Session, reservation_data: ReservationCreate) -> Reservation:
        """
        Create a new reservation.
        
        Validates:
        - Item exists and is available
        - Buyer exists and is not the seller
        
        Side effects:
        - Creates reservation with expiry time
        - Updates item status to 'reserved'
        """
        settings = get_settings()
        
        # Get and validate item
        item = ItemService.get_item(db, reservation_data.item_id)
        
        # Check item is available
        if item.status == "reserved":
            raise ConflictException(detail="Item is already reserved")
        if item.status == "sold":
            raise ConflictException(detail="Item is already sold")
        
        # Validate buyer exists
        buyer = UserService.get_user(db, reservation_data.buyer_id)
        
        # Buyer cannot be the seller
        if item.seller_id == reservation_data.buyer_id:
            raise BadRequestException(detail="Cannot reserve your own item")
        
        # Calculate expiry time
        now = datetime.utcnow()
        expires_at = now + timedelta(hours=settings.RESERVATION_DURATION_HOURS)
        
        # Create reservation
        reservation = Reservation(
            item_id=reservation_data.item_id,
            buyer_id=reservation_data.buyer_id,
            status="active",
            expires_at=expires_at
        )
        db.add(reservation)
        
        # Update item status
        item.status = "reserved"
        
        db.commit()
        db.refresh(reservation)
        return reservation
    
    @staticmethod
    def cancel_reservation(db: Session, reservation_id: int, user_id: int) -> Reservation:
        """
        Cancel an active reservation.
        
        Validates:
        - Reservation exists and is active
        - User is either the buyer or the seller
        
        Side effects:
        - Updates reservation status to 'cancelled'
        - Updates item status to 'available'
        """
        reservation = ReservationService.get_reservation(db, reservation_id)
        
        # Check reservation is active
        if reservation.status != "active":
            raise ConflictException(detail=f"Cannot cancel reservation: status is '{reservation.status}'")
        
        # Get the item to check seller
        item = reservation.item
        
        # User must be buyer or seller
        if user_id != reservation.buyer_id and user_id != item.seller_id:
            raise ForbiddenException(detail="Only the buyer or seller can cancel this reservation")
        
        # Update reservation status
        reservation.status = "cancelled"
        
        # Update item status back to available
        item.status = "available"
        
        db.commit()
        db.refresh(reservation)
        return reservation
    
    @staticmethod
    def complete_reservation(db: Session, reservation_id: int) -> Reservation:
        """
        Complete a reservation (called when seller confirms sale).
        
        Side effects:
        - Updates reservation status to 'completed'
        - Updates item status to 'sold'
        """
        reservation = ReservationService.get_reservation(db, reservation_id)
        
        if reservation.status != "active":
            raise ConflictException(detail=f"Cannot complete reservation: status is '{reservation.status}'")
        
        reservation.status = "completed"
        reservation.item.status = "sold"
        
        db.commit()
        db.refresh(reservation)
        return reservation
    
    @staticmethod
    def expire_reservations(db: Session) -> int:
        """
        Expire all reservations past their expiry time.
        
        Returns the number of expired reservations.
        """
        now = datetime.utcnow()
        
        # Find all active reservations that have expired
        expired_reservations = db.query(Reservation).filter(
            Reservation.status == "active",
            Reservation.expires_at <= now
        ).all()
        
        count = 0
        for reservation in expired_reservations:
            reservation.status = "expired"
            reservation.item.status = "available"
            count += 1
        
        if count > 0:
            db.commit()
        
        return count
    
    @staticmethod
    def _check_and_expire_if_needed(db: Session, reservation: Reservation) -> bool:
        """
        Check if a single reservation should be expired and expire it if so.
        
        Returns True if the reservation was expired.
        """
        if reservation.status != "active":
            return False
        
        now = datetime.utcnow()
        if reservation.expires_at <= now:
            reservation.status = "expired"
            reservation.item.status = "available"
            db.commit()
            db.refresh(reservation)
            return True
        
        return False
    
    @staticmethod
    def get_active_reservation_for_item(db: Session, item_id: int) -> Optional[Reservation]:
        """Get the active reservation for an item, if any."""
        reservation = db.query(Reservation).filter(
            Reservation.item_id == item_id,
            Reservation.status == "active"
        ).first()
        
        if reservation:
            ReservationService._check_and_expire_if_needed(db, reservation)
            # Re-fetch to get updated status
            if reservation.status != "active":
                return None
        
        return reservation
