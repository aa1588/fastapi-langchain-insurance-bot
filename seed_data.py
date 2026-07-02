from database import SessionLocal, init_db, Homeowner, Policy, Claim
from datetime import datetime

def seed_database():
    """Add sample data for testing"""
    db = SessionLocal()
    
    # Check if data already exists
    if db.query(Homeowner).count() > 0:
        print("Database already has data. Skipping seed.")
        db.close()
        return
    
    # Create sample homeowners
    homeowners = [
        Homeowner(
            name="John Smith",
            email="john.smith@email.com",
            phone="555-0101",
            address="123 Oak Street, Springfield"
        ),
        Homeowner(
            name="Sarah Johnson",
            email="sarah.j@email.com",
            phone="555-0102",
            address="456 Maple Avenue, Riverside"
        ),
        Homeowner(
            name="Michael Brown",
            email="mbrown@email.com",
            phone="555-0103",
            address="789 Pine Road, Lakeside"
        )
    ]
    
    db.add_all(homeowners)
    db.commit()
    
    # Create sample policies
    policies = [
        Policy(
            homeowner_id=1,
            policy_number="POL-2024-001",
            coverage_amount=250000.00,
            premium=125.00,
            start_date="2024-01-01",
            end_date="2025-01-01",
            status="active"
        ),
        Policy(
            homeowner_id=2,
            policy_number="POL-2024-002",
            coverage_amount=350000.00,
            premium=175.00,
            start_date="2024-03-15",
            end_date="2025-03-15",
            status="active"
        ),
        Policy(
            homeowner_id=3,
            policy_number="POL-2024-003",
            coverage_amount=180000.00,
            premium=95.00,
            start_date="2024-02-01",
            end_date="2025-02-01",
            status="active"
        )
    ]
    
    db.add_all(policies)
    db.commit()
    
    # Create sample claims
    claims = [
        Claim(
            policy_id=1,
            claim_number="CLM-2024-101",
            claim_type="Water Damage",
            amount=5000.00,
            description="Burst pipe in basement caused flooding",
            status="approved"
        ),
        Claim(
            policy_id=2,
            claim_number="CLM-2024-102",
            claim_type="Storm Damage",
            amount=12000.00,
            description="Roof damage from severe storm",
            status="pending"
        )
    ]
    
    db.add_all(claims)
    db.commit()
    
    print("Sample data added successfully!")
    db.close()

if __name__ == "__main__":
    init_db()
    seed_database()
