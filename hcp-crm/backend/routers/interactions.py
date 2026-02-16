"""
/api/interactions – CRUD endpoints for HCP interaction records.
"""
import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db, InteractionDB
from schemas import InteractionCreate, InteractionUpdate, InteractionResponse
from typing import List

router = APIRouter()


@router.post("/log")
async def log_interaction(payload: InteractionCreate, db: Session = Depends(get_db)):
    """
    Log a new HCP interaction (called from the form's 'Log Interaction' button).
    Uses LangGraph log_interaction tool internally for AI summarization.
    """
    from agents.hcp_agent import log_interaction as agent_log

    result = agent_log.invoke({
        "hcp_name": payload.hcpName,
        "interaction_type": payload.interactionType,
        "date": payload.date or "",
        "time": payload.time or "",
        "attendees": payload.attendees or "",
        "topics_discussed": payload.topicsDiscussed or "",
        "sentiment": payload.sentiment or "Neutral",
        "materials_shared": ", ".join(payload.materialsShared),
        "samples_distributed": ", ".join(payload.samplesDistributed),
        "outcomes": payload.outcomes or "",
        "follow_up_actions": payload.followUpActions or "",
    })

    if not result.get("success"):
        raise HTTPException(status_code=500, detail=result.get("error", "Log failed"))

    return {
        "interaction_id": result["interaction_id"],
        "ai_summary": result["ai_summary"],
        "message": result["message"],
    }


@router.get("/", response_model=List[dict])
async def list_interactions(
    hcp_name: str = None,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
):
    query = db.query(InteractionDB)
    if hcp_name:
        query = query.filter(InteractionDB.hcp_name.ilike(f"%{hcp_name}%"))
    interactions = query.order_by(InteractionDB.created_at.desc()).offset(skip).limit(limit).all()

    return [
        {
            "id": i.id,
            "hcp_name": i.hcp_name,
            "interaction_type": i.interaction_type,
            "date": i.date,
            "sentiment": i.sentiment,
            "ai_summary": i.ai_summary,
            "created_at": str(i.created_at),
        }
        for i in interactions
    ]


@router.get("/{interaction_id}")
async def get_interaction(interaction_id: int, db: Session = Depends(get_db)):
    interaction = db.query(InteractionDB).filter(InteractionDB.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return {
        "id": interaction.id,
        "hcp_name": interaction.hcp_name,
        "interaction_type": interaction.interaction_type,
        "date": interaction.date,
        "time": interaction.time,
        "attendees": interaction.attendees,
        "topics_discussed": interaction.topics_discussed,
        "materials_shared": json.loads(interaction.materials_shared or "[]"),
        "samples_distributed": json.loads(interaction.samples_distributed or "[]"),
        "sentiment": interaction.sentiment,
        "outcomes": interaction.outcomes,
        "follow_up_actions": interaction.follow_up_actions,
        "ai_summary": interaction.ai_summary,
        "created_at": str(interaction.created_at),
    }


@router.patch("/{interaction_id}")
async def edit_interaction(
    interaction_id: int,
    payload: InteractionUpdate,
    db: Session = Depends(get_db),
):
    """Edit a logged interaction. Uses LangGraph edit_interaction tool."""
    from agents.hcp_agent import edit_interaction as agent_edit

    results = []
    update_data = payload.dict(exclude_none=True)

    for field, value in update_data.items():
        # Convert camelCase → snake_case
        snake_field = ''.join(['_' + c.lower() if c.isupper() else c for c in field]).lstrip('_')
        result = agent_edit.invoke({
            "interaction_id": interaction_id,
            "field": snake_field,
            "new_value": str(value) if not isinstance(value, list) else json.dumps(value),
        })
        results.append(result)

    if all(r.get("success") for r in results):
        return {"success": True, "updates": results}
    raise HTTPException(status_code=400, detail=str(results))


@router.delete("/{interaction_id}")
async def delete_interaction(interaction_id: int, db: Session = Depends(get_db)):
    interaction = db.query(InteractionDB).filter(InteractionDB.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    db.delete(interaction)
    db.commit()
    return {"success": True, "message": f"Interaction {interaction_id} deleted"}
