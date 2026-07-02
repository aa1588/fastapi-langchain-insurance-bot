from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

# SQLite database setup
DATABASE_URL = "sqlite:///./insurance.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Database Models
class Homeowner(Base):
    __tablename__ = "homeowners"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    phone = Column(String)
    address = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

class Policy(Base):
    __tablename__ = "policies"
    
    id = Column(Integer, primary_key=True, index=True)
    homeowner_id = Column(Integer, index=True)
    policy_number = Column(String, unique=True, index=True)
    coverage_amount = Column(Float)
    premium = Column(Float)
    start_date = Column(String)
    end_date = Column(String)
    status = Column(String, default="active")

class Claim(Base):
    __tablename__ = "claims"
    
    id = Column(Integer, primary_key=True, index=True)
    policy_id = Column(Integer, index=True)
    claim_number = Column(String, unique=True, index=True)
    claim_type = Column(String)
    amount = Column(Float)
    description = Column(String)
    status = Column(String, default="pending")
    filed_date = Column(DateTime, default=datetime.utcnow)

# Create tables
def init_db():
    Base.metadata.create_all(bind=engine)

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
