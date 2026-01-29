from sqlalchemy import Column, Integer, String, Text, Numeric, DateTime, ForeignKey, CheckConstraint, func
from sqlalchemy.orm import relationship
from app.database import Base


class Item(Base):
    """Item model - represents marketplace listings."""
    
    __tablename__ = "items"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    price = Column(Numeric(10, 2), nullable=False)
    status = Column(String(20), nullable=False, default="available", index=True)
    seller_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id", ondelete="RESTRICT"), nullable=False)
    created_at = Column(DateTime, nullable=False, server_default=func.now())
    updated_at = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())
    
    # Constraints
    __table_args__ = (
        CheckConstraint("status IN ('available', 'reserved', 'sold')", name="check_item_status"),
        CheckConstraint("price >= 0", name="check_price_non_negative"),
    )
    
    # Relationships
    seller = relationship("User", back_populates="items")
    category = relationship("Category", back_populates="items")
    reservation = relationship("Reservation", back_populates="item", uselist=False, cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Item(id={self.id}, title='{self.title}', status='{self.status}')>"
