"""
/api/chat endpoint – powers the AI Assistant chat panel on the frontend.
Receives user natural-language input → runs LangGraph agent → returns
extracted fields + suggestions + reply.
"""
from fastapi import APIRouter
from schemas import ChatRequest, ChatResponse
from agents.hcp_agent import run_agent

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat_with_agent(request: ChatRequest):
    """
    Chat endpoint for the AI Assistant panel.
    
    - Receives free-form text describing an HCP interaction
    - Runs the LangGraph agent (gemma2-9b-it via Groq)
    - Extracts structured fields to auto-fill the form
    - Returns follow-up suggestions
    - Supports edit requests: "Change HCP name to Dr. Gupta"
    """
    result = run_agent(
        user_message=request.message,
        current_form=request.current_form or {},
    )

    return ChatResponse(
        reply=result.get("reply", "Done!"),
        extracted_fields=result.get("extracted_fields", {}),
        suggestions=result.get("suggestions", []),
        tool_used=result.get("tool_used"),
    )
