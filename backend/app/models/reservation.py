from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, CheckConstraint, func
from sqlalchemy.orm import relationship
from app.database import Base


class Reservation(Base):
    """Reservation model - records when a buyer reserves an item."""
    
    __tablename__ = "reservations"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    item_id = Column(Integer, ForeignKey("items.id", ondelete="CASCADE"), nullable=False, unique=True)
    buyer_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    status = Column(String(20), nullable=False, default="active", index=True)
    created_at = Column(DateTime, nullable=False, server_default=func.now())
    expires_at = Column(DateTime, nullable=False)
    
    # Constraints
    __table_args__ = (
        CheckConstraint(
            "status IN ('active', 'completed', 'cancelled', 'expired')", 
            name="check_reservation_status"
        ),
    )
    
    # Relationships
    item = relationship("Item", back_populates="reservation")
    buyer = relationship("User", back_populates="reservations")
    
    def __repr__(self):
        return f"<Reservation(id={self.id}, item_id={self.item_id}, status='{self.status}')>"
