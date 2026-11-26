"""Pydantic request / response schemas for WapiDesk V2."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Shared primitives
# ---------------------------------------------------------------------------
class Source(BaseModel):
    id: str
    title: str
    category: str
    snippet: str


class KnowledgeAnswer(BaseModel):
    question: str
    answer: str
    sources: List[Source] = Field(default_factory=list)
    confidence: float
    flagged_for_qa: bool = False


class MessageIn(BaseModel):
    channel: Literal["whatsapp", "web"] = "whatsapp"
    sender: str = Field(..., description="Phone number or session identifier")
    text: str = Field(..., min_length=1, max_length=4000)
    conversation_id: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class AgentReply(BaseModel):
    conversation_id: str
    reply: str
    intent: str
    confidence: float
    sources: List[Source] = Field(default_factory=list)
    memory_used: List[str] = Field(default_factory=list)
    action_taken: Optional[str] = None
    handed_to_human: bool = False
    window_active: bool = True
    model_used: Optional[str] = None
    latency_ms: Optional[float] = None
    cost_usd: Optional[float] = None


# ---------------------------------------------------------------------------
# Orders (FR-W3 - lookups)
# ---------------------------------------------------------------------------
class OrderStatus(BaseModel):
    order_id: str
    customer_id: str
    status: str
    estimated_delivery: str
    items: List[str] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Bookings (FR-W3 - actions)
# ---------------------------------------------------------------------------
class BookingCreate(BaseModel):
    customer_id: str
    customer_name: str = ""
    service: str
    date: str
    time: str
    notes: str = ""


class BookingOut(BaseModel):
    booking_id: str
    customer_id: str
    service: str
    date: str
    time: str
    status: str
    created_at: str
    cancelled_at: Optional[str] = None


# ---------------------------------------------------------------------------
# Complaints / Tickets (FR-W4)
# ---------------------------------------------------------------------------
class ComplaintCreate(BaseModel):
    customer_id: str
    customer_contact: str
    category: str = "general"
    priority: Literal["low", "medium", "high", "urgent"] = "medium"
    description: str


class ComplaintOut(BaseModel):
    ticket_id: str
    customer_id: str
    channel: str
    category: str
    priority: str
    description: str
    status: str
    created_at: str
    updated_at: str
    resolution_notes: Optional[str] = None
    sla_timestamp: str


# ---------------------------------------------------------------------------
# Conversations & Handoff (FR-W6)
# ---------------------------------------------------------------------------
class ConversationOut(BaseModel):
    conversation_id: str
    channel: str
    customer_id: str
    messages: List[Dict[str, Any]] = Field(default_factory=list)
    status: str
    handed_off_at: Optional[str] = None
    summary: Optional[str] = None
    window_expires_at: Optional[str] = None
    window_active: bool = True


class HandoffReceipt(BaseModel):
    conversation_id: str
    status: str
    handed_off_at: str
    transcript: List[Dict[str, Any]]
    summary: str
    priority: str = "medium"
    suggested_actions: List[str] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# CSAT & Analytics (FR-W7)
# ---------------------------------------------------------------------------
class CsatCapture(BaseModel):
    conversation_id: str
    rating: int = Field(..., ge=1, le=5)
    comment: str = ""


class CsatStats(BaseModel):
    count: int
    average: float
    trend: List[Dict[str, Any]] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Broadcasts & Opt-Out (FR-W8)
# ---------------------------------------------------------------------------
class BroadcastRequest(BaseModel):
    template: str
    audience: str = "opted_in"
    template_name: Optional[str] = None


class BroadcastResult(BaseModel):
    recipients: int
    opted_out_skipped: int
    broadcast_id: str


class OptOutRequest(BaseModel):
    customer_id: str


# ---------------------------------------------------------------------------
# Meta WhatsApp HSM Templates (24-Hour Rule Compliance)
# ---------------------------------------------------------------------------
class TemplateSendRequest(BaseModel):
    customer_id: str
    template_name: str
    language: str = "en_US"
    parameters: Dict[str, str] = Field(default_factory=dict)


class TemplateSendResult(BaseModel):
    success: bool
    message_id: str
    customer_id: str
    template_name: str
    window_opened: bool = True
