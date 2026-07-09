from typing import Any
from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.agents.hcp_agent import hcp_interaction_graph

router = APIRouter(prefix="/api", tags=["hcp-interactions"])


class InteractionRequest(BaseModel):
    note: str | None = Field(default=None, description="Conversational interaction note")
    form: dict[str, Any] | None = Field(default=None, description="Structured form payload")


@router.post("/interactions/log")
def log_interaction(payload: InteractionRequest):
    state = {"note": payload.note or "", "form": payload.form or {}}
    result = hcp_interaction_graph.invoke(state)
    return result["response"]


@router.patch("/interactions/{interaction_id}")
def edit_interaction(interaction_id: int, payload: InteractionRequest):
    # Edit Interaction tool entry point: in production this would load the current
    # row, diff the representative-approved changes, and persist audit metadata.
    state = {"note": payload.note or "", "form": {"id": interaction_id, **(payload.form or {})}}
    result = hcp_interaction_graph.invoke(state)
    return result["response"]
