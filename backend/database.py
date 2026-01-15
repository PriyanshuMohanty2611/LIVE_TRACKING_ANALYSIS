import os
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Get DB URL from env or use default for local testing
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost/traffic_db")

# Ensure the driver is specified if not present (common issue)
if DATABASE_URL and not DATABASE_URL.startswith("postgresql+psycopg2://") and DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg2://")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class TrafficLog(Base):
    __tablename__ = "traffic_logs"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Counts
    person_count = Column(Integer, default=0)
    two_wheeler_count = Column(Integer, default=0)
    car_count = Column(Integer, default=0)
    heavy_count = Column(Integer, default=0)
    
    # Congestion
    congestion_status = Column(String, default="FREE FLOW")
    congestion_score = Column(Float, default=0.0)

class Incident(Base):
    __tablename__ = "incidents"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    incident_type = Column(String) # collision, fight, fire
    details = Column(String, nullable=True) # Optional extra info

def init_db():
    """Create tables if they don't exist"""
    try:
        Base.metadata.create_all(bind=engine)
        print("Database tables created successfully.")
    except Exception as e:
        print(f"Error creating database tables: {e}")
        print("Ensure PostgreSQL is running and DATABASE_URL is correct.")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
