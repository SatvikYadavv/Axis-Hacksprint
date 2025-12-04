"""
Database Models using SQLAlchemy ORM
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, Text, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

Base = declarative_base()

class UserRole(str, enum.Enum):
    CITIZEN = "citizen"
    WORKER = "worker"
    ADMIN = "admin"

class IssueStatus(str, enum.Enum):
    OPEN = "open"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    REJECTED = "rejected"

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True, index=True)
    password = Column(String(255))
    name = Column(String(255))
    phone = Column(String(20))
    role = Column(String(50))  # citizen, worker, admin
    profile_picture = Column(String(255), nullable=True)
    bio = Column(Text, nullable=True)
    average_rating = Column(Float, default=0.0)
    total_reviews = Column(Integer, default=0)
    kyc_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    issues_reported = relationship("Issue", foreign_keys="Issue.citizen_id", back_populates="citizen")
    bids_placed = relationship("Bid", foreign_keys="Bid.worker_id", back_populates="worker")
    reviews_received = relationship("Review", foreign_keys="Review.worker_id", back_populates="worker")
    transactions_as_citizen = relationship("Transaction", foreign_keys="Transaction.citizen_id", back_populates="citizen")
    transactions_as_worker = relationship("Transaction", foreign_keys="Transaction.worker_id", back_populates="worker")

class Issue(Base):
    __tablename__ = "issues"
    
    id = Column(Integer, primary_key=True)
    citizen_id = Column(Integer, ForeignKey("users.id"))
    title = Column(String(255))
    description = Column(Text)
    category = Column(String(100))  # Pothole, Water Leakage, Garbage, etc.
    latitude = Column(Float)
    longitude = Column(Float)
    address = Column(String(500))
    status = Column(String(50), default="open")  # open, assigned, in_progress, completed
    image_url = Column(String(255), nullable=True)
    is_spam = Column(Boolean, default=False)
    urgency_level = Column(Integer, default=0)  # 0-5 scale (ML-predicted)
    predicted_duration = Column(Integer, nullable=True)  # in hours (ML-predicted)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    
    # Relationships
    citizen = relationship("User", foreign_keys=[citizen_id], back_populates="issues_reported")
    bids = relationship("Bid", back_populates="issue", cascade="all, delete-orphan")
    transaction = relationship("Transaction", back_populates="issue", uselist=False)
    verification = relationship("Verification", back_populates="issue", uselist=False)

class Bid(Base):
    __tablename__ = "bids"
    
    id = Column(Integer, primary_key=True)
    issue_id = Column(Integer, ForeignKey("issues.id"))
    worker_id = Column(Integer, ForeignKey("users.id"))
    amount = Column(Float)
    timeline_days = Column(Integer)  # number of days to complete
    description = Column(Text)
    status = Column(String(50), default="pending")  # pending, accepted, rejected, completed
    is_fraudulent = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    issue = relationship("Issue", back_populates="bids")
    worker = relationship("User", foreign_keys=[worker_id], back_populates="bids_placed")

class Transaction(Base):
    __tablename__ = "transactions"
    
    id = Column(Integer, primary_key=True)
    issue_id = Column(Integer, ForeignKey("issues.id"))
    bid_id = Column(Integer, ForeignKey("bids.id"), nullable=True)
    citizen_id = Column(Integer, ForeignKey("users.id"))
    worker_id = Column(Integer, ForeignKey("users.id"))
    amount = Column(Float)
    status = Column(String(50), default="created")  # created, pending, completed, failed
    payment_method = Column(String(50), nullable=True)  # razorpay, upi, etc.
    transaction_hash = Column(String(255), nullable=True)
    escrow_held = Column(Boolean, default=True)  # Escrow payment model
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    
    # Relationships
    issue = relationship("Issue", back_populates="transaction")
    citizen = relationship("User", foreign_keys=[citizen_id], back_populates="transactions_as_citizen")
    worker = relationship("User", foreign_keys=[worker_id], back_populates="transactions_as_worker")

class Review(Base):
    __tablename__ = "reviews"
    
    id = Column(Integer, primary_key=True)
    issue_id = Column(Integer, ForeignKey("issues.id"))
    worker_id = Column(Integer, ForeignKey("users.id"))
    citizen_id = Column(Integer, ForeignKey("users.id"))
    rating = Column(Integer)  # 1-5 stars
    comment = Column(Text)
    quality_score = Column(Integer, nullable=True)  # 1-5 (work quality)
    timeliness_score = Column(Integer, nullable=True)  # 1-5 (completed on time)
    professionalism_score = Column(Integer, nullable=True)  # 1-5
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    worker = relationship("User", foreign_keys=[worker_id], back_populates="reviews_received")

class Verification(Base):
    __tablename__ = "verifications"
    
    id = Column(Integer, primary_key=True)
    issue_id = Column(Integer, ForeignKey("issues.id"))
    admin_id = Column(Integer, ForeignKey("users.id"))
    status = Column(String(50))  # approved, rejected, flagged
    remarks = Column(Text)
    before_image = Column(String(255), nullable=True)
    after_image = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    issue = relationship("Issue", back_populates="verification")

class HeatmapCache(Base):
    __tablename__ = "heatmap_cache"
    
    id = Column(Integer, primary_key=True)
    category = Column(String(100))
    grid_x = Column(Float)  # Geographic grid coordinate
    grid_y = Column(Float)
    issue_count = Column(Integer, default=0)
    last_updated = Column(DateTime, default=datetime.utcnow)
    
class NotificationLog(Base):
    __tablename__ = "notification_logs"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    type = Column(String(100))  # bid_received, issue_accepted, work_completed, etc.
    title = Column(String(255))
    message = Column(Text)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class UserSkills(Base):
    __tablename__ = "user_skills"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    skill = Column(String(100))  # Plumbing, Electrical, Civil, etc.
    proficiency_level = Column(String(50))  # beginner, intermediate, expert
    years_experience = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)