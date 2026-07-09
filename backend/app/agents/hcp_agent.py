from __future__ import annotations

import json
from datetime import datetime
from typing import Any, TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph import END, StateGraph

from app.core.config import settings
from app.db.models import HCPInteraction, SessionLocal


class InteractionState(TypedDict, total=False):
    note: str
    form: dict[str, Any]
    extracted: dict[str, Any]
    compliance_flags: list[str]
    follow_ups: list[str]
    interaction_id: int
    response: dict[str, Any]


def _llm() -> ChatGroq:
    return ChatGroq(model=settings.groq_model, api_key=settings.groq_api_key, temperature=0.1)


def extract_interaction(state: InteractionState) -> InteractionState:
    """Log Interaction tool: LLM extracts structured CRM fields from chat notes."""
    if state.get("form"):
        state["extracted"] = state["form"]
        return state

    prompt = """Extract a JSON object for a pharma CRM HCP interaction with keys:
    hcp_name, interaction_type, interaction_at_iso, attendees, topics_discussed,
    materials_shared, samples_distributed, sentiment, outcomes, follow_up_actions.
    Return only valid JSON. Use Neutral sentiment unless clear."""
    message = _llm().invoke([SystemMessage(content=prompt), HumanMessage(content=state.get("note", ""))])
    try:
        state["extracted"] = json.loads(message.content)
    except json.JSONDecodeError:
        state["extracted"] = {
            "hcp_name": "Unknown HCP",
            "interaction_type": "Meeting",
            "topics_discussed": state.get("note", ""),
            "sentiment": "Neutral",
            "follow_up_actions": [],
        }
    return state


def validate_compliance(state: InteractionState) -> InteractionState:
    """Validate Compliance tool: checks required fields and life-sciences risk signals."""
    data = state.get("extracted", {})
    flags: list[str] = []
    if not data.get("hcp_name") or data.get("hcp_name") == "Unknown HCP":
        flags.append("HCP name requires confirmation before submission.")
    raw_text = " ".join(str(value) for value in data.values()).lower()
    if "off-label" in raw_text or "unapproved" in raw_text:
        flags.append("Potential off-label discussion detected; route for compliance review.")
    if data.get("samples_distributed") and "consent" not in raw_text:
        flags.append("Sample distribution needs consent/license confirmation.")
    state["compliance_flags"] = flags
    return state


def suggest_followups(state: InteractionState) -> InteractionState:
    """Suggest Follow-ups tool: blends extracted actions with AI next-best action defaults."""
    data = state.get("extracted", {})
    actions = list(data.get("follow_up_actions") or [])
    if "brochure" in str(data).lower() and not actions:
        actions.append("Send approved product brochure and log fulfillment status.")
    if data.get("sentiment", "Neutral").lower() == "positive":
        actions.append("Schedule follow-up meeting in 2 weeks.")
    state["follow_ups"] = actions or ["Review interaction and plan next outreach cadence."]
    return state


def persist_interaction(state: InteractionState) -> InteractionState:
    """Persists the logged or edited interaction to SQL."""
    data = state.get("extracted", {})
    interaction_at = data.get("interaction_at_iso")
    parsed_at = datetime.fromisoformat(interaction_at) if interaction_at else datetime.utcnow()
    with SessionLocal() as session:
        record = HCPInteraction(
            hcp_name=data.get("hcp_name", "Unknown HCP"),
            interaction_type=data.get("interaction_type", "Meeting"),
            interaction_at=parsed_at,
            attendees=data.get("attendees", []),
            topics_discussed=data.get("topics_discussed", ""),
            materials_shared=data.get("materials_shared", []),
            samples_distributed=data.get("samples_distributed", []),
            sentiment=data.get("sentiment", "Neutral"),
            outcomes=data.get("outcomes", ""),
            follow_up_actions=state.get("follow_ups", []),
            compliance_flags=state.get("compliance_flags", []),
            source="chat" if state.get("note") else "form",
            raw_note=state.get("note", ""),
        )
        session.add(record)
        session.commit()
        session.refresh(record)
        state["interaction_id"] = record.id
    return state


def finalize(state: InteractionState) -> InteractionState:
    state["response"] = {
        "interaction_id": state.get("interaction_id"),
        "interaction": state.get("extracted", {}),
        "compliance_flags": state.get("compliance_flags", []),
        "follow_up_actions": state.get("follow_ups", []),
    }
    return state


def build_graph():
    graph = StateGraph(InteractionState)
    graph.add_node("log_interaction", extract_interaction)
    graph.add_node("validate_compliance", validate_compliance)
    graph.add_node("suggest_followups", suggest_followups)
    graph.add_node("persist_interaction", persist_interaction)
    graph.add_node("finalize", finalize)
    graph.set_entry_point("log_interaction")
    graph.add_edge("log_interaction", "validate_compliance")
    graph.add_edge("validate_compliance", "suggest_followups")
    graph.add_edge("suggest_followups", "persist_interaction")
    graph.add_edge("persist_interaction", "finalize")
    graph.add_edge("finalize", END)
    return graph.compile()


hcp_interaction_graph = build_graph()
