"""
Pydantic schemas for request/response models
"""

from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


# ==================
# Chat Schemas
# ==================
class ChatRequest(BaseModel):
    """Request model for chat endpoint"""
    message: str
    current_form: dict = {}


class ChatResponse(BaseModel):
    """Response model for chat endpoint with enhanced AI features"""
    reply: str
    extracted_fields: dict = {}
    suggestions: list = []
    tool_used: Optional[str] = None


# ==================
# Interaction Schemas
# ==================
class InteractionCreate(BaseModel):
    """Request model for creating interaction - matches frontend Redux state"""
    hcpName: str
    interactionType: str
    date: str
    time: Optional[str] = ""
    attendees: Optional[str] = ""
    topicsDiscussed: Optional[str] = ""
    sentiment: str = "Neutral"
    materialsShared: List[str] = []
    samplesDistributed: List[str] = []
    outcomes: Optional[str] = ""
    followUpActions: Optional[str] = ""


class InteractionUpdate(BaseModel):
    """Request model for updating interaction"""
    hcpName: Optional[str] = None
    interactionType: Optional[str] = None
    date: Optional[str] = None
    time: Optional[str] = None
    attendees: Optional[str] = None
    topicsDiscussed: Optional[str] = None
    sentiment: Optional[str] = None
    materialsShared: Optional[List[str]] = None
    samplesDistributed: Optional[List[str]] = None
    outcomes: Optional[str] = None
    followUpActions: Optional[str] = None


class InteractionResponse(BaseModel):
    """Response model for interaction"""
    id: int
    hcp_name: str
    specialty: Optional[str]
    date: str
    notes: Optional[str]
    sentiment: str
    materials: List[str]
    ai_summary: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ==================
# HCP Schemas
# ==================
class HCPSearchResult(BaseModel):
    """HCP search result model"""
    id: int
    name: str
    specialty: Optional[str]
    total_interactions: int
    last_interaction_date: Optional[str]
    overall_sentiment: str

    class Config:
        from_attributes = True


class HCPHistoryResponse(BaseModel):
    """HCP interaction history response"""
    hcp_name: str
    total_interactions: int
    interactions: List[dict]
    sentiment_trend: dict
