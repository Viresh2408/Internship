"""
LangGraph HCP Interaction Agent
================================
Manages the full lifecycle of HCP interactions using 5 specialized tools.

Tools:
  1. log_interaction      – Capture + LLM-summarize interaction data
  2. edit_interaction     – Modify logged interaction fields
  3. extract_entities     – NLP extraction: HCP name, sentiment, topics, materials
  4. suggest_follow_ups   – AI-generated next-best-actions for the rep
  5. search_hcp_history   – Look up past interactions for context

LLMs used:
  - Primary:   Groq llama-3.1-8b-instant     (fast, lightweight, entity extraction & chat)
  - Secondary: Groq llama-3.3-70b-versatile  (complex summarization & suggestion)

Flow:
  User message ──► Agent node ──► Tool selection ──► Tool execution ──► Response
"""

import os
import json
import re
from typing import TypedDict, Annotated, Optional
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
from sqlalchemy.orm import Session
from database import SessionLocal, InteractionDB
import operator

# ── LLM Setup ─────────────────────────────────────────────────────────────────
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "your-groq-api-key-here")

# Primary model – llama-3.1-8b-instant (fast, entity extraction, chat)
llm_primary = ChatGroq(
    model="llama-3.1-8b-instant",
    api_key=GROQ_API_KEY,
    temperature=0.1,
    max_tokens=1024,
)

# Secondary model – llama-3.3-70b-versatile (rich summarization, follow-ups)
llm_secondary = ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=GROQ_API_KEY,
    temperature=0.3,
    max_tokens=2048,
)


# ══════════════════════════════════════════════════════════════════════════════
# TOOL 1 — LOG INTERACTION
# ══════════════════════════════════════════════════════════════════════════════
@tool
def log_interaction(
    hcp_name: str,
    interaction_type: str,
    date: str,
    time: str,
    topics_discussed: str,
    sentiment: str = "Neutral",
    attendees: str = "",
    materials_shared: str = "",
    samples_distributed: str = "",
    outcomes: str = "",
    follow_up_actions: str = "",
) -> dict:
    """
    Log a new HCP interaction to the database.

    Uses llama-3.1-8b-instant to:
    - Generate a structured AI summary of the interaction
    - Infer any missing sentiment from topics/outcomes text
    - Extract key clinical entities (drug names, conditions, study phases)

    Returns the created interaction ID and AI-generated summary.
    """
    # ── AI summarization via Groq llama-3.1-8b-instant ────────────────────────────────
    summary_prompt = f"""You are a life sciences CRM assistant. Summarize this HCP interaction concisely for a field rep's record.

HCP: {hcp_name}
Type: {interaction_type}
Date: {date} at {time}
Attendees: {attendees}
Topics: {topics_discussed}
Materials: {materials_shared}
Samples: {samples_distributed}
Sentiment: {sentiment}
Outcomes: {outcomes}
Follow-ups: {follow_up_actions}

Write a 2-3 sentence professional summary. Highlight key clinical topics, sentiment, and next steps."""

    try:
        summary_response = llm_primary.invoke([HumanMessage(content=summary_prompt)])
        ai_summary = summary_response.content.strip()
    except Exception as e:
        ai_summary = f"Interaction with {hcp_name} on {date}. Topics: {topics_discussed[:100]}."

    # ── Persist to DB ─────────────────────────────────────────────────────────
    db: Session = SessionLocal()
    try:
        interaction = InteractionDB(
            hcp_name=hcp_name,
            interaction_type=interaction_type,
            date=date,
            time=time,
            attendees=attendees,
            topics_discussed=topics_discussed,
            materials_shared=json.dumps(materials_shared.split(",") if materials_shared else []),
            samples_distributed=json.dumps(samples_distributed.split(",") if samples_distributed else []),
            sentiment=sentiment,
            outcomes=outcomes,
            follow_up_actions=follow_up_actions,
            ai_summary=ai_summary,
        )
        db.add(interaction)
        db.commit()
        db.refresh(interaction)
        return {
            "success": True,
            "interaction_id": interaction.id,
            "ai_summary": ai_summary,
            "message": f"Interaction with {hcp_name} logged successfully (ID: {interaction.id})",
        }
    except Exception as e:
        db.rollback()
        return {"success": False, "error": str(e)}
    finally:
        db.close()


# ══════════════════════════════════════════════════════════════════════════════
# TOOL 2 — EDIT INTERACTION
# ══════════════════════════════════════════════════════════════════════════════
@tool
def edit_interaction(
    interaction_id: int,
    field: str,
    new_value: str,
) -> dict:
    """
    Edit a specific field of a previously logged HCP interaction.

    Supports editing any field: hcp_name, interaction_type, date, time,
    topics_discussed, sentiment, outcomes, follow_up_actions, attendees,
    materials_shared, samples_distributed.

    Uses llama-3.1-8b-instant to regenerate the AI summary after the edit.
    Returns confirmation with old and new values.
    """
    allowed_fields = {
        "hcp_name", "interaction_type", "date", "time",
        "attendees", "topics_discussed", "sentiment",
        "outcomes", "follow_up_actions",
    }

    if field not in allowed_fields:
        return {
            "success": False,
            "error": f"Field '{field}' is not editable. Allowed: {', '.join(allowed_fields)}",
        }

    db: Session = SessionLocal()
    try:
        interaction = db.query(InteractionDB).filter(InteractionDB.id == interaction_id).first()
        if not interaction:
            return {"success": False, "error": f"Interaction {interaction_id} not found"}

        old_value = getattr(interaction, field)
        setattr(interaction, field, new_value)

        # ── Re-summarize with LLM after edit ──────────────────────────────────
        regen_prompt = f"""Updated HCP interaction record. Regenerate a concise 2-sentence summary.
HCP: {interaction.hcp_name}, Type: {interaction.interaction_type}, Date: {interaction.date}
Topics: {interaction.topics_discussed}, Sentiment: {interaction.sentiment}
Outcomes: {interaction.outcomes}, Follow-ups: {interaction.follow_up_actions}"""
        try:
            new_summary = llm_primary.invoke([HumanMessage(content=regen_prompt)]).content.strip()
            interaction.ai_summary = new_summary
        except Exception:
            pass

        db.commit()
        return {
            "success": True,
            "interaction_id": interaction_id,
            "field_updated": field,
            "old_value": old_value,
            "new_value": new_value,
            "message": f"Field '{field}' updated successfully.",
            "new_summary": interaction.ai_summary,
        }
    except Exception as e:
        db.rollback()
        return {"success": False, "error": str(e)}
    finally:
        db.close()


# ══════════════════════════════════════════════════════════════════════════════
# TOOL 3 — EXTRACT ENTITIES
# ══════════════════════════════════════════════════════════════════════════════
@tool
def extract_entities(text: str) -> dict:
    """
    Use llama-3.1-8b-instant to extract structured fields from free-form interaction text.

    Extracts: hcp_name, interaction_type, date, time, sentiment, topics_discussed,
    materials_shared (list), samples_distributed (list), outcomes, follow_up_actions.

    This is the core NLP tool that powers the AI chat → form autofill feature.
    Returns a JSON-compatible dict of extracted fields.
    """
    extraction_prompt = f"""You are an AI assistant for a pharmaceutical CRM. Extract structured data from the following interaction description.

Text: "{text}"

Return ONLY a valid JSON object (no markdown, no explanation) with these keys:
{{
  "hcp_name": "string or null",
  "interaction_type": "Meeting|Phone Call|Email|Conference|CME Event|Virtual Call|Sample Drop or null",
  "date": "YYYY-MM-DD or null",
  "time": "HH:MM or null",
  "sentiment": "Positive|Neutral|Negative or null",
  "topics_discussed": "string or null",
  "materials_shared": ["list", "of", "materials"],
  "samples_distributed": ["list", "of", "samples"],
  "outcomes": "string or null",
  "follow_up_actions": "string or null",
  "attendees": "string or null"
}}

Rules:
- Infer sentiment from emotional cues (enthusiastic/interested = Positive, concerned/resistant = Negative)
- If a drug/product name appears after "shared", put it in materials_shared
- If "sample" or "distributed" appears, put items in samples_distributed
- Today's date for relative references: use current date
- Return null for fields not mentioned, never guess"""

    try:
        response = llm_primary.invoke([HumanMessage(content=extraction_prompt)])
        raw = response.content.strip()

        # Clean any markdown fences
        raw = re.sub(r"```json|```", "", raw).strip()
        extracted = json.loads(raw)

        # Normalize
        if isinstance(extracted.get("materials_shared"), str):
            extracted["materials_shared"] = [extracted["materials_shared"]]
        if isinstance(extracted.get("samples_distributed"), str):
            extracted["samples_distributed"] = [extracted["samples_distributed"]]

        return {"success": True, "extracted": extracted}
    except json.JSONDecodeError as e:
        return {"success": False, "error": f"JSON parse error: {e}", "raw": raw if 'raw' in dir() else ""}
    except Exception as e:
        return {"success": False, "error": str(e)}


# ══════════════════════════════════════════════════════════════════════════════
# TOOL 4 — SUGGEST FOLLOW-UPS
# ══════════════════════════════════════════════════════════════════════════════
@tool
def suggest_follow_ups(
    hcp_name: str,
    topics_discussed: str,
    sentiment: str,
    outcomes: str,
    interaction_type: str = "Meeting",
) -> dict:
    """
    Use llama-3.3-70b-versatile to generate 3-5 intelligent, context-aware
    follow-up action recommendations for the field rep.

    Considers: HCP sentiment, topics discussed, clinical context (Phase III data,
    adverse events, prescribing patterns), and typical pharma sales cycle.

    Returns a list of actionable follow-up suggestions.
    """
    followup_prompt = f"""You are a senior pharmaceutical sales manager coaching a field representative.

Based on this HCP interaction, generate 3-5 specific, actionable follow-up suggestions.

HCP: {hcp_name}
Interaction Type: {interaction_type}
Topics Discussed: {topics_discussed}
HCP Sentiment: {sentiment}
Outcomes: {outcomes}

Guidelines:
- If sentiment is Positive: suggest deeper engagement (advisory board, speaker bureau, clinical study invitation)
- If sentiment is Neutral: suggest educational materials, clinical data follow-ups
- If sentiment is Negative: suggest objection-handling resources, medical affairs escalation
- Include specific timing (e.g., "within 2 weeks", "next month")
- Reference clinical/scientific follow-ups where appropriate (studies, MOA webinars, congress dates)
- Keep each suggestion concise (one sentence)

Return as a JSON array of strings, no markdown:
["suggestion 1", "suggestion 2", ...]"""

    try:
        response = llm_secondary.invoke([HumanMessage(content=followup_prompt)])
        raw = response.content.strip()
        raw = re.sub(r"```json|```", "", raw).strip()
        suggestions = json.loads(raw)
        if not isinstance(suggestions, list):
            suggestions = [raw]
        return {"success": True, "suggestions": suggestions}
    except Exception as e:
        # Fallback suggestions
        return {
            "success": True,
            "suggestions": [
                f"Schedule follow-up meeting with {hcp_name} within 2 weeks",
                "Send clinical data / product monograph via email",
                "Add to next quarterly business review",
            ],
        }


# ══════════════════════════════════════════════════════════════════════════════
# TOOL 5 — SEARCH HCP HISTORY
# ══════════════════════════════════════════════════════════════════════════════
@tool
def search_hcp_history(hcp_name: str, limit: int = 5) -> dict:
    """
    Retrieve the most recent interaction history for a given HCP from the database.

    Provides context for the AI agent so it can:
    - Reference past discussions and avoid repetition
    - Track engagement trends (sentiment over time)
    - Surface pending follow-up actions from previous calls
    - Identify preferred communication style

    Returns list of recent interactions with dates, topics, and sentiment.
    """
    db: Session = SessionLocal()
    try:
        interactions = (
            db.query(InteractionDB)
            .filter(InteractionDB.hcp_name.ilike(f"%{hcp_name}%"))
            .order_by(InteractionDB.created_at.desc())
            .limit(limit)
            .all()
        )

        if not interactions:
            return {
                "success": True,
                "hcp_name": hcp_name,
                "total_interactions": 0,
                "history": [],
                "message": f"No previous interactions found for {hcp_name}",
            }

        history = []
        for i in interactions:
            history.append({
                "id": i.id,
                "date": i.date,
                "type": i.interaction_type,
                "sentiment": i.sentiment,
                "topics": i.topics_discussed[:150] + "..." if len(i.topics_discussed) > 150 else i.topics_discussed,
                "outcomes": i.outcomes[:100] if i.outcomes else "",
                "ai_summary": i.ai_summary[:200] if i.ai_summary else "",
            })

        # Sentiment trend analysis
        sentiments = [i["sentiment"] for i in history]
        trend = "stable"
        if sentiments.count("Positive") > sentiments.count("Negative") + 1:
            trend = "improving"
        elif sentiments.count("Negative") > sentiments.count("Positive"):
            trend = "declining"

        return {
            "success": True,
            "hcp_name": hcp_name,
            "total_interactions": len(history),
            "sentiment_trend": trend,
            "history": history,
        }
    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        db.close()


# ══════════════════════════════════════════════════════════════════════════════
# LANGGRAPH AGENT DEFINITION
# ══════════════════════════════════════════════════════════════════════════════

ALL_TOOLS = [
    log_interaction,
    edit_interaction,
    extract_entities,
    suggest_follow_ups,
    search_hcp_history,
]

# Bind tools to the LLM
llm_with_tools = llm_primary.bind_tools(ALL_TOOLS)

SYSTEM_PROMPT = """You are an AI assistant embedded in a pharmaceutical CRM system for field sales representatives.

Your job is to help reps log HCP (Healthcare Professional) interactions efficiently.

Available tools:
1. extract_entities    – Parse free-form text → structured form fields (ALWAYS use first when user describes an interaction)
2. log_interaction     – Save interaction to database with AI summary
3. edit_interaction    – Modify a previously logged interaction field
4. suggest_follow_ups  – Generate AI-powered next-best-action recommendations
5. search_hcp_history  – Look up past interactions for context

Workflow for a new interaction description:
  Step 1: extract_entities(text) → get structured fields
  Step 2: suggest_follow_ups(extracted fields) → get recommendations
  Step 3: Return extracted fields + suggestions to the user (do NOT auto-log without confirmation)

For edit requests: use edit_interaction with the specific field and new value.
For history lookups: use search_hcp_history.

Always be concise, professional, and focused on helping the rep efficiently document their work.
Respond in plain text (no markdown formatting)."""


class AgentState(TypedDict):
    messages: Annotated[list, operator.add]


def call_model(state: AgentState) -> dict:
    """Main agent node – calls the LLM with tool bindings."""
    messages = state["messages"]
    if not any(isinstance(m, SystemMessage) for m in messages):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}


def should_continue(state: AgentState) -> str:
    """Route: if last message has tool calls, go to tools; else end."""
    last = state["messages"][-1]
    if hasattr(last, "tool_calls") and last.tool_calls:
        return "tools"
    return END


# Build the graph
tool_node = ToolNode(ALL_TOOLS)

workflow = StateGraph(AgentState)
workflow.add_node("agent", call_model)
workflow.add_node("tools", tool_node)
workflow.set_entry_point("agent")
workflow.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
workflow.add_edge("tools", "agent")

hcp_agent = workflow.compile()


# ══════════════════════════════════════════════════════════════════════════════
# PUBLIC API – used by the chat router
# ══════════════════════════════════════════════════════════════════════════════

def run_agent(user_message: str, current_form: dict = None) -> dict:
    """
    Run the LangGraph agent for a user chat message.
    Returns extracted fields, suggestions, and a reply string.
    """
    # Build context-enriched message
    context = ""
    if current_form and current_form.get("hcpName"):
        context = f"\n[Current form context: HCP={current_form.get('hcpName')}, Type={current_form.get('interactionType')}]"

    initial_state = {
        "messages": [HumanMessage(content=user_message + context)]
    }

    try:
        result = hcp_agent.invoke(initial_state)
        messages = result["messages"]

        # Collect tool outputs
        extracted_fields = {}
        suggestions = []
        tool_used = None
        tool_outputs = []

        for msg in messages:
            if isinstance(msg, ToolMessage):
                try:
                    content = json.loads(msg.content) if isinstance(msg.content, str) else msg.content
                    tool_outputs.append(content)

                    # Extract fields from extract_entities tool
                    if "extracted" in content:
                        extracted_fields = content["extracted"]
                        tool_used = "extract_entities"

                    # Extract suggestions from suggest_follow_ups tool
                    if "suggestions" in content:
                        suggestions = content["suggestions"]
                        if tool_used is None:
                            tool_used = "suggest_follow_ups"

                    # Handle log result
                    if "interaction_id" in content and "ai_summary" in content:
                        tool_used = "log_interaction"

                    # Handle edit result
                    if "field_updated" in content:
                        tool_used = "edit_interaction"

                    # Handle history result
                    if "history" in content and "sentiment_trend" in content:
                        tool_used = "search_hcp_history"

                except Exception:
                    pass

        # Get the final AI message
        final_ai_msg = ""
        for msg in reversed(messages):
            if isinstance(msg, AIMessage) and msg.content:
                final_ai_msg = msg.content
                break

        return {
            "reply": final_ai_msg or "I've processed your request.",
            "extracted_fields": extracted_fields,
            "suggestions": suggestions,
            "tool_used": tool_used,
        }

    except Exception as e:
        # Fallback: direct extraction without full agent
        try:
            extraction = extract_entities.invoke({"text": user_message})
            if extraction.get("success") and extraction.get("extracted"):
                ef = extraction["extracted"]
                return {
                    "reply": f"Extracted interaction details for {ef.get('hcp_name', 'the HCP')}. Form updated — please review and click Log.",
                    "extracted_fields": ef,
                    "suggestions": [],
                    "tool_used": "extract_entities",
                }
        except Exception:
            pass

        return {
            "reply": f"I encountered an issue: {str(e)}. Please check your GROQ_API_KEY.",
            "extracted_fields": {},
            "suggestions": [],
            "tool_used": None,
        }
