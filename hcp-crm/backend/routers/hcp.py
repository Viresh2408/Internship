from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel

from database import get_db, HCPDB, InteractionDB

router = APIRouter()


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


@router.get("/search", response_model=List[HCPSearchResult])
async def search_hcp(
    query: str = Query(..., min_length=1),
    db: Session = Depends(get_db)
):
    """
    Search for HCPs by name
    
    Args:
        query: Search query string
    
    Returns:
        List of matching HCPs
    """
    hcps = db.query(HCPDB).filter(
        HCPDB.name.ilike(f"%{query}%")
    ).limit(20).all()
    
    return hcps


@router.get("/history/{hcp_name}", response_model=HCPHistoryResponse)
async def get_hcp_history(
    hcp_name: str,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """
    Get interaction history for a specific HCP
    
    Args:
        hcp_name: Name of the HCP
        limit: Maximum number of interactions to return
    
    Returns:
        Interaction history with sentiment trend
    """
    from agents.hcp_agent import search_hcp_history
    
    result = search_hcp_history(hcp_name, limit)
    
    if result["status"] == "error":
        raise HTTPException(status_code=400, detail=result["message"])
    
    if result["count"] == 0:
        raise HTTPException(status_code=404, detail=f"No history found for {hcp_name}")
    
    return HCPHistoryResponse(
        hcp_name=result["hcp_name"],
        total_interactions=result["count"],
        interactions=result["interactions"],
        sentiment_trend=result["sentiment_trend"]
    )


@router.get("/list", response_model=List[HCPSearchResult])
async def list_all_hcps(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    List all HCPs in the system
    
    Returns:
        List of all HCPs with their summary info
    """
    hcps = db.query(HCPDB).order_by(
        HCPDB.total_interactions.desc()
    ).offset(skip).limit(limit).all()
    
    return hcps
