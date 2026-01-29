from sqlalchemy.orm import Session
from typing import Optional, List
from app.models.user import User
from app.schemas.user import UserCreate
from app.exceptions import NotFoundException, ConflictException


class UserService:
    """Service for user-related business logic."""
    
    @staticmethod
    def get_user(db: Session, user_id: int) -> User:
        """Get a user by ID."""
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise NotFoundException(detail=f"User with id {user_id} not found")
        return user
    
    @staticmethod
    def get_user_by_email(db: Session, email: str) -> Optional[User]:
        """Get a user by email."""
        return db.query(User).filter(User.email == email).first()
    
    @staticmethod
    def list_users(db: Session) -> List[User]:
        """List all users."""
        return db.query(User).all()
    
    @staticmethod
    def create_user(db: Session, user_data: UserCreate) -> User:
        """Create a new user."""
        # Check if email already exists
        existing = UserService.get_user_by_email(db, user_data.email)
        if existing:
            raise ConflictException(detail=f"User with email {user_data.email} already exists")
        
        user = User(
            email=user_data.email,
            name=user_data.name
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    
    @staticmethod
    def delete_user(db: Session, user_id: int) -> None:
        """Delete a user."""
        user = UserService.get_user(db, user_id)
        db.delete(user)
        db.commit()
