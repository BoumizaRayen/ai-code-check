"""
AI-Code-Check (ACC) — Pydantic Schemas
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Dict, List, Any
from datetime import datetime


# ─── Auth Schemas ────────────────────────────────────────────

class UserRegister(BaseModel):
    email: str = Field(..., min_length=5, max_length=255)
    name: str = Field(..., min_length=2, max_length=100)
    password: str = Field(..., min_length=6, max_length=128)


class UserLogin(BaseModel):
    email: str
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    name: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    email: Optional[str] = Field(None, min_length=5, max_length=255)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# ─── Analysis Schemas ────────────────────────────────────────

class FeatureDetail(BaseModel):
    value: float
    score: float
    label: str


class AnalysisResponse(BaseModel):
    id: int
    filename: str
    language: str
    lines_of_code: int
    file_size: int
    score: float
    verdict: str
    confidence: float
    heuristic_score: float
    ml_score: float
    features: Dict[str, FeatureDetail]
    suspect_patterns: List[str]
    summary: str
    analyzed_at: datetime

    class Config:
        from_attributes = True


class AnalysisListItem(BaseModel):
    id: int
    filename: str
    language: str
    lines_of_code: int
    score: float
    verdict: str
    confidence: float
    analyzed_at: datetime

    class Config:
        from_attributes = True


# ─── Stats Schemas ───────────────────────────────────────────

class StatsResponse(BaseModel):
    total_analyses: int
    average_score: float
    human_count: int
    uncertain_count: int
    ai_count: int
    languages_analyzed: Dict[str, int]
    recent_analyses: List[AnalysisListItem]


# ─── Generic Response ────────────────────────────────────────

class APIResponse(BaseModel):
    status: str = "success"
    message: Optional[str] = None
    data: Optional[Any] = None
