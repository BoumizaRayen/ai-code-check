"""
AI-Code-Check (ACC) — Database Models
"""
from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    name = Column(String(100), nullable=False)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc),
                        onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    analyses = relationship("Analysis", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User(id={self.id}, email='{self.email}')>"


class Analysis(Base):
    __tablename__ = "analyses"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    filename = Column(String(255), nullable=False)
    language = Column(String(50), nullable=False)
    lines_of_code = Column(Integer, default=0)
    file_size = Column(Integer, default=0)  # in bytes

    # Results
    score = Column(Float, default=0.0)  # 0-100
    verdict = Column(String(50), default="unknown")  # human, uncertain, ai_probable
    confidence = Column(Float, default=0.0)  # 0-1

    # Detailed features (stored as JSON string)
    features_json = Column(Text, default="{}")
    suspect_patterns_json = Column(Text, default="[]")
    summary = Column(Text, default="")

    # Scores breakdown
    heuristic_score = Column(Float, default=0.0)
    ml_score = Column(Float, default=0.0)

    # Metadata
    analyzed_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    user = relationship("User", back_populates="analyses")

    def __repr__(self):
        return f"<Analysis(id={self.id}, filename='{self.filename}', score={self.score})>"
