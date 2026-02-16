"""
Enhanced HCP History API Endpoint
==================================
Provides clean, deduplicated interaction history with automatic duplicate detection and removal.
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db, InteractionDB
from typing import List, Optional
import json

router = APIRouter()


@router.get("/history/{hcp_name}")
async def get_hcp_history(
    hcp_name: str,
    limit: int = Query(default=100, ge=1, le=500),
    auto_fix_duplicates: bool = Query(default=False),
    db: Session = Depends(get_db)
):
    """
    Get interaction history for a specific HCP.
    
    Args:
        hcp_name: Name of the HCP to search for
        limit: Maximum number of interactions to return (default: 100)
        auto_fix_duplicates: If True, automatically remove duplicate entries (default: False)
    
    Returns:
        {
            "hcp_name": str,
            "total_interactions": int,
            "duplicates_found": int,
            "duplicates_removed": int,
            "interactions": [...],
            "sentiment_summary": {...}
        }
    """
    
    # Check for duplicates first
    duplicate_groups = db.query(
        InteractionDB.date,
        func.count(InteractionDB.id).label('count')
    ).filter(
        InteractionDB.hcp_name.ilike(f"%{hcp_name}%")
    ).group_by(
        InteractionDB.date
    ).having(
        func.count(InteractionDB.id) > 1
    ).all()
    
    duplicates_found = sum(count - 1 for _, count in duplicate_groups)
    duplicates_removed = 0
    
    # Auto-fix duplicates if requested
    if auto_fix_duplicates and duplicates_found > 0:
        for date, _ in duplicate_groups:
            # Get all interactions for this HCP on this date
            dup_interactions = (
                db.query(InteractionDB)
                .filter(
                    InteractionDB.hcp_name.ilike(f"%{hcp_name}%"),
                    InteractionDB.date == date
                )
                .order_by(InteractionDB.created_at)
                .all()
            )
            
            if len(dup_interactions) > 1:
                # Keep the first one, remove the rest
                for dup in dup_interactions[1:]:
                    db.delete(dup)
                    duplicates_removed += 1
        
        db.commit()
    
    # Fetch clean history
    interactions = (
        db.query(InteractionDB)
        .filter(InteractionDB.hcp_name.ilike(f"%{hcp_name}%"))
        .order_by(InteractionDB.date.desc(), InteractionDB.created_at.desc())
        .limit(limit)
        .all()
    )
    
    if not interactions:
        return {
            "success": False,
            "message": f"No interactions found for '{hcp_name}'",
            "hcp_name": hcp_name,
            "total_interactions": 0,
            "duplicates_found": duplicates_found,
            "duplicates_removed": duplicates_removed,
            "interactions": []
        }
    
    # Calculate sentiment summary
    sentiment_counts = {"Positive": 0, "Neutral": 0, "Negative": 0}
    for interaction in interactions:
        sentiment = interaction.sentiment or "Neutral"
        if sentiment in sentiment_counts:
            sentiment_counts[sentiment] += 1
    
    total = len(interactions)
    sentiment_summary = {
        "positive_percentage": round((sentiment_counts["Positive"] / total) * 100, 1),
        "neutral_percentage": round((sentiment_counts["Neutral"] / total) * 100, 1),
        "negative_percentage": round((sentiment_counts["Negative"] / total) * 100, 1),
        "trend": "improving" if sentiment_counts["Positive"] > sentiment_counts["Negative"] else (
            "declining" if sentiment_counts["Negative"] > sentiment_counts["Positive"] else "stable"
        )
    }
    
    # Format interactions for response
    formatted_interactions = []
    for interaction in interactions:
        formatted_interactions.append({
            "id": interaction.id,
            "date": interaction.date,
            "time": interaction.time,
            "interaction_type": interaction.interaction_type,
            "sentiment": interaction.sentiment,
            "topics_discussed": interaction.topics_discussed,
            "materials_shared": json.loads(interaction.materials_shared or "[]"),
            "samples_distributed": json.loads(interaction.samples_distributed or "[]"),
            "outcomes": interaction.outcomes,
            "follow_up_actions": interaction.follow_up_actions,
            "ai_summary": interaction.ai_summary,
            "created_at": str(interaction.created_at)
        })
    
    return {
        "success": True,
        "hcp_name": interactions[0].hcp_name,
        "total_interactions": total,
        "duplicates_found": duplicates_found,
        "duplicates_removed": duplicates_removed,
        "sentiment_summary": sentiment_summary,
        "interactions": formatted_interactions
    }


@router.post("/cleanup-duplicates")
async def cleanup_all_duplicates(
    hcp_name: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Scan and remove all duplicate interactions.
    
    Args:
        hcp_name: Optional - filter by HCP name. If None, clean all duplicates.
    
    Returns:
        Statistics about duplicates found and removed
    """
    query = db.query(
        InteractionDB.hcp_name,
        InteractionDB.date,
        func.count(InteractionDB.id).label('count')
    )
    
    if hcp_name:
        query = query.filter(InteractionDB.hcp_name.ilike(f"%{hcp_name}%"))
    
    duplicate_groups = query.group_by(
        InteractionDB.hcp_name,
        InteractionDB.date
    ).having(
        func.count(InteractionDB.id) > 1
    ).all()
    
    removed_count = 0
    cleaned_hcps = []
    
    for hcp, date, count in duplicate_groups:
        # Get all interactions for this HCP on this date
        dup_interactions = (
            db.query(InteractionDB)
            .filter(
                InteractionDB.hcp_name == hcp,
                InteractionDB.date == date
            )
            .order_by(InteractionDB.created_at)
            .all()
        )
        
        if len(dup_interactions) > 1:
            # Keep the first one, remove the rest
            kept_id = dup_interactions[0].id
            for dup in dup_interactions[1:]:
                db.delete(dup)
                removed_count += 1
            
            cleaned_hcps.append({
                "hcp_name": hcp,
                "date": date,
                "kept_id": kept_id,
                "removed_count": count - 1
            })
    
    db.commit()
    
    return {
        "success": True,
        "message": f"Successfully cleaned {removed_count} duplicate(s)",
        "total_duplicates_removed": removed_count,
        "cleaned_records": cleaned_hcps
    }
