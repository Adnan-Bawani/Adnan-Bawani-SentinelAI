"""
SentinelAI - SQLAlchemy ORM Models
Defines User, DetectionEvent, IPReputation, and MitigationAction models.
Compatible with MySQL and SQLite.
"""

from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime, Text, Enum
)
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    phone_number = Column(String(20), nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), default="analyst", nullable=False) # admin, analyst, auditor
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class DetectionEvent(Base):
    __tablename__ = "detection_events"

    incident_id = Column(String(64), primary_key=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    source_ip = Column(String(45), nullable=False, index=True)
    destination_ip = Column(String(45), default="192.168.1.10")
    source_port = Column(Integer, nullable=True)
    destination_port = Column(Integer, nullable=True)
    protocol = Column(String(10), default="TCP")
    predicted_class = Column(String(50), nullable=False)
    is_threat = Column(Boolean, default=False, index=True)
    confidence = Column(Float, nullable=False)
    risk_score = Column(Float, nullable=False)
    risk_tier = Column(String(10), nullable=False, index=True) # LOW, MEDIUM, HIGH
    action_taken = Column(String(50), default="LOGGED")
    explanation = Column(Text, nullable=True)

class MitigationAction(Base):
    __tablename__ = "mitigation_actions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    ip_address = Column(String(45), nullable=False, index=True)
    action_type = Column(String(20), nullable=False) # BLOCK, QUARANTINE, UNBLOCK, WHITELIST
    operator = Column(String(50), nullable=False)
    reason = Column(Text, nullable=False)
    duration_minutes = Column(Integer, nullable=True)

class IPReputation(Base):
    __tablename__ = "ip_reputation"

    ip_address = Column(String(45), primary_key=True)
    first_seen = Column(DateTime, default=datetime.utcnow)
    last_seen = Column(DateTime, default=datetime.utcnow)
    total_violations = Column(Integer, default=0)
    cumulative_risk_score = Column(Float, default=0.0)
    current_status = Column(String(20), default="ACTIVE", index=True) # ACTIVE, QUARANTINED, BLOCKED, WHITELISTED
    repeat_multiplier = Column(Float, default=1.0)
    quarantine_expiry = Column(DateTime, nullable=True)
