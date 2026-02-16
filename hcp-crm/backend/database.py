from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

# Database URL from environment or default to SQLite
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./hcp_crm.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# Database Models
class InteractionDB(Base):
    """HCP Interaction records - Enhanced schema"""
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    hcp_name = Column(String, index=True, nullable=False)
    
    # Enhanced fields for pharmaceutical CRM
    interaction_type = Column(String, nullable=True)  # Meeting, Phone Call, Email, etc.
    date = Column(String, nullable=False)
    time = Column(String, nullable=True)  # HH:MM format
    attendees = Column(String, nullable=True)  # Comma-separated or free text
    
    # Core interaction content
    topics_discussed = Column(Text, nullable=True)
    sentiment = Column(String, default="Neutral")
    
    # Materials and samples
    materials_shared = Column(JSON, default=[])  # JSON array of materials
    samples_distributed = Column(JSON, default=[])  # JSON array of samples
    
    # Outcomes and next steps
    outcomes = Column(Text, nullable=True)
    follow_up_actions = Column(Text, nullable=True)
    
    # AI-generated content
    ai_summary = Column(Text, nullable=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class HCPDB(Base):
    """Healthcare Professional profiles"""
    __tablename__ = "hcps"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    specialty = Column(String, nullable=True)
    email = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    hospital = Column(String, nullable=True)
    total_interactions = Column(Integer, default=0)
    last_interaction_date = Column(String, nullable=True)
    overall_sentiment = Column(String, default="Neutral")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# Dependency to get database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Helper function to create all tables
def create_tables():
    """Create all database tables defined in models"""
    Base.metadata.create_all(bind=engine)
