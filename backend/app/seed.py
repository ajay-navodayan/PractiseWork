"""
Seed script to populate the database with realistic dummy data.
Run with: python -m app.seed
"""

from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from app.database import SessionLocal, engine, Base
from app.models import User, Category, Item, Reservation


def seed_database():
    """Populate database with demo data."""
    
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        # Clear existing data
        db.query(Reservation).delete()
        db.query(Item).delete()
        db.query(Category).delete()
        db.query(User).delete()
        db.commit()
        
        print("Creating users...")
        
        # Create users: 1 seller, 2 buyers
        seller = User(
            email="alex.seller@campus.edu",
            name="Alex Johnson"
        )
        buyer1 = User(
            email="sam.buyer@campus.edu",
            name="Sam Wilson"
        )
        buyer2 = User(
            email="jordan.buyer@campus.edu",
            name="Jordan Lee"
        )
        
        db.add_all([seller, buyer1, buyer2])
        db.commit()
        db.refresh(seller)
        db.refresh(buyer1)
        db.refresh(buyer2)
        
        print(f"  Created: {seller.name} (Seller)")
        print(f"  Created: {buyer1.name} (Buyer)")
        print(f"  Created: {buyer2.name} (Buyer)")
        
        print("\nCreating categories...")
        
        # Create categories
        electronics = Category(name="Electronics")
        furniture = Category(name="Furniture")
        books = Category(name="Books")
        tickets = Category(name="Tickets")
        
        db.add_all([electronics, furniture, books, tickets])
        db.commit()
        db.refresh(electronics)
        db.refresh(furniture)
        db.refresh(books)
        db.refresh(tickets)
        
        print(f"  Created: {electronics.name}")
        print(f"  Created: {furniture.name}")
        print(f"  Created: {books.name}")
        print(f"  Created: {tickets.name}")
        
        print("\nCreating items...")
        
        # Item 1: Available - Study Desk (Furniture)
        study_desk = Item(
            title="IKEA Study Desk",
            description="Minimalist white desk, 120x60cm. Perfect condition, used for one semester.",
            price=75.00,
            seller_id=seller.id,
            category_id=furniture.id,
            status="available"
        )
        
        # Item 2: Available - Physics Textbook (Books)
        physics_book = Item(
            title="Physics for Scientists & Engineers",
            description="Serway & Jewett, 10th Edition. Some highlighting, all pages intact.",
            price=45.00,
            seller_id=seller.id,
            category_id=books.id,
            status="available"
        )
        
        # Item 3: Reserved - Dell Laptop (Electronics)
        dell_laptop = Item(
            title="Dell XPS 13 Laptop",
            description="2023 model, Intel i7, 16GB RAM, 512GB SSD. Includes charger and case.",
            price=650.00,
            seller_id=seller.id,
            category_id=electronics.id,
            status="reserved"
        )
        
        # Item 4: Sold - Office Chair (Furniture)
        office_chair = Item(
            title="Ergonomic Office Chair",
            description="Mesh back, adjustable height. Great for long study sessions.",
            price=120.00,
            seller_id=seller.id,
            category_id=furniture.id,
            status="sold"
        )
        
        # Item 5: Available - Concert Tickets
        concert_tickets = Item(
            title="Spring Concert Tickets (2x)",
            description="Two tickets for the Spring Music Festival, April 15th. Section B, Row 5.",
            price=80.00,
            seller_id=seller.id,
            category_id=tickets.id,
            status="available"
        )
        
        db.add_all([study_desk, physics_book, dell_laptop, office_chair, concert_tickets])
        db.commit()
        db.refresh(dell_laptop)
        db.refresh(office_chair)
        
        print(f"  Created: {study_desk.title} (Available)")
        print(f"  Created: {physics_book.title} (Available)")
        print(f"  Created: {dell_laptop.title} (Reserved)")
        print(f"  Created: {office_chair.title} (Sold)")
        print(f"  Created: {concert_tickets.title} (Available)")
        
        print("\nCreating reservations...")
        
        # Reservation for Dell Laptop - expires in 7 minutes
        laptop_reservation = Reservation(
            item_id=dell_laptop.id,
            buyer_id=buyer1.id,
            status="active",
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=10)
        )
        
        # Completed reservation for Office Chair
        chair_reservation = Reservation(
            item_id=office_chair.id,
            buyer_id=buyer2.id,
            status="completed",
            expires_at=datetime.now(timezone.utc) - timedelta(hours=1)  # Already passed
        )
        
        db.add_all([laptop_reservation, chair_reservation])
        db.commit()
        
        print(f"  Created: Active reservation for {dell_laptop.title} by {buyer1.name}")
        print(f"           Expires in ~7 minutes")
        print(f"  Created: Completed reservation for {office_chair.title} by {buyer2.name}")
        
        print("\n✓ Seed data created successfully!")
        print("\nSummary:")
        print(f"  Users: 3 (1 seller, 2 buyers)")
        print(f"  Categories: 4")
        print(f"  Items: 5 (3 available, 1 reserved, 1 sold)")
        print(f"  Reservations: 2 (1 active, 1 completed)")
        
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
