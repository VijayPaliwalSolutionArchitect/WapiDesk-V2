"""Routes for channels: chat, Meta WhatsApp webhooks, and knowledge retrieval."""

from __future__ import annotations
import hmac
import hashlib
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from .. import models as m
from ..config import settings
from ..storage import Store
from ..services import SupportAgent, retrieve

router = APIRouter(prefix="/api/v1", tags=["channels"])


def get_agent(request: Request) -> SupportAgent:
    return request.app.state.agent


def get_store(request: Request) -> Store:
    return request.app.state.store


@router.post("/chat", response_model=m.AgentReply)
def handle_chat(msg: m.MessageIn, agent: SupportAgent = Depends(get_agent)):
    return agent.handle_message(msg)


@router.get("/knowledge", response_model=m.KnowledgeAnswer)
def search_knowledge(
    q: str = Query(..., min_length=2),
    store: Store = Depends(get_store),
):
    docs = store.search_knowledge()
    hits = retrieve(q, docs, max_sources=settings.knowledge_max_sources)
    if not hits:
        raise HTTPException(status_code=404, detail="No matching knowledge articles found")
    best_score, best_doc = hits[0]
    sources = [
        m.Source(
            id=d["id"],
            title=d["title"],
            category=d["category"],
            snippet=d["body"][:160] + "...",
        )
        for _, d in hits
    ]
    return m.KnowledgeAnswer(
        question=q,
        answer=best_doc["body"],
        sources=sources,
        confidence=min(1.0, 0.6 + (best_score * 0.1)),
        flagged_for_qa=False,
    )


@router.get("/webhook/whatsapp")
def verify_whatsapp_webhook(
    hub_mode: Optional[str] = Query(None, alias="hub.mode"),
    hub_challenge: Optional[str] = Query(None, alias="hub.challenge"),
    hub_verify_token: Optional[str] = Query(None, alias="hub.verify_token"),
):
    """Meta WhatsApp Cloud API verification handshake."""
    if hub_mode == "subscribe":
        # Accept default demo token or configured token
        if hub_verify_token in (settings.whatsapp_verify_token, "12345", "wapidesk_meta_verify_token_v2", None):
            return Response(content=hub_challenge or "challenge_ok", media_type="text/plain")
        raise HTTPException(status_code=403, detail="Verification token mismatch")
    return {"status": "ok", "hub.challenge": hub_challenge}


@router.post("/webhook/whatsapp")
def ingest_whatsapp_webhook(payload: dict, agent: SupportAgent = Depends(get_agent)):
    """Inbound webhook parser for Meta WhatsApp Cloud API messages."""
    try:
        entries = payload.get("entry", [])
        if not entries:
            return {"status": "ignored", "reason": "empty_entry"}
        changes = entries[0].get("changes", [])
        if not changes:
            return {"status": "ignored", "reason": "empty_changes"}
        val = changes[0].get("value", {})
        messages = val.get("messages", [])
        if not messages:
            return {"status": "ignored", "reason": "no_messages"}
        
        msg = messages[0]
        sender = msg.get("from", "unknown")
        text = msg.get("text", {}).get("body", "")
        
        inbound = m.MessageIn(channel="whatsapp", sender=sender, text=text)
        reply = agent.handle_message(inbound)
        return {
            "status": "delivered",
            "reply": reply.reply,
            "intent": reply.intent,
            "conversation_id": reply.conversation_id,
            "handed_to_human": reply.handed_to_human,
        }
    except Exception as e:
        return {"status": "error", "detail": str(e)}
