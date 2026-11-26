"""Desk endpoints: live agent handoff, conversation inspection, and customer memory."""

from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, Request
from .. import models as m
from ..storage import Store

router = APIRouter(prefix="/api/v1/desk", tags=["desk"])


def get_store(request: Request) -> Store:
    return request.app.state.store


@router.get("/conversations/{conversation_id}", response_model=m.ConversationOut)
def get_conversation(conversation_id: str, store: Store = Depends(get_store)):
    conv = store.get_conversation(conversation_id)
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return m.ConversationOut(**conv)


@router.post("/conversations/{conversation_id}/handoff", response_model=m.HandoffReceipt)
def handoff_conversation(conversation_id: str, store: Store = Depends(get_store)):
    conv = store.get_conversation(conversation_id)
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    summary = conv.get("summary") or "Customer requested live representative handoff."
    store.set_conversation_status(conversation_id, "handed_off", summary)
    
    return m.HandoffReceipt(
        conversation_id=conversation_id,
        status="handed_off",
        handed_off_at=conv.get("handed_off_at") or "just_now",
        transcript=conv["messages"],
        summary=summary,
        priority="high" if any(w in summary.lower() for w in ["damaged", "refund", "urgent"]) else "medium",
        suggested_actions=["Verify customer order history", "Confirm return/replacement eligibility", "Review complaint logs"],
    )


@router.post("/conversations/{conversation_id}/resume")
def resume_bot(conversation_id: str, store: Store = Depends(get_store)):
    conv = store.get_conversation(conversation_id)
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    store.set_conversation_status(conversation_id, "active", summary="Bot resumed after live agent completion.")
    return {"status": "active", "conversation_id": conversation_id, "message": "Automated WhatsApp bot resumed."}


@router.get("/memory/{customer_id}")
def get_customer_memory(customer_id: str, store: Store = Depends(get_store)):
    items = store.get_memory(customer_id)
    return {"customer_id": customer_id, "items": items}


@router.delete("/memory/{customer_id}")
def forget_customer_memory(customer_id: str, store: Store = Depends(get_store)):
    """DPDP 2023 / GDPR Right to be Forgotten compliance."""
    deleted = store.forget_memory(customer_id)
    return {"customer_id": customer_id, "deleted_items": deleted, "status": "forgotten"}
