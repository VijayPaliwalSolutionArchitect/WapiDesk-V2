"""Business logic for WapiDesk V2: Intent scoring, RAG citations, 24-hr window & deterministic handoff."""

from __future__ import annotations

import re
import time
from collections import Counter
from typing import Any, Dict, List, Optional, Tuple

from . import models as m
from .ai_router import global_router
from .config import Settings
from .guardrails import check_prompt_injection, check_whatsapp_compliance, redact_pii
from .storage import Store

INTENT_KEYWORDS = {
    "greeting": ["hi", "hello", "hey", "good morning", "good evening", "namaste"],
    "order_status": ["status", "order", "track", "tracking", "where is my", "package", "shipped"],
    "booking": ["book", "appointment", "slot", "consult", "schedule", "reserve", "clinic"],
    "complaint": ["complaint", "refund", "return", "damaged", "defective", "wrong item", "not working", "issue", "problem", "broken"],
    "human": ["human", "agent", "person", "representative", "talk to", "executive", "customer care", "real person"],
    "broadcast_optout": ["stop", "stop messages", "stop sending", "unsubscribe", "opt out", "no more updates", "stop promos"],
    "csat": ["rate", "feedback", "satisfaction", "csat"],
    "thanks": ["thanks", "thank you", "thankyou", "great", "awesome"],
}

_HIT_CONFIDENCE = {1: 0.65, 2: 0.85, 3: 0.95}

EXPLICIT_INTENT = {
    "human": ["talk to a human", "i want a human", "talk to an agent", "put me through", "real person", "human agent", "need a human", "human please", "representative"],
    "complaint": ["i want to file a complaint", "file a complaint", "register a complaint", "damaged package"],
    "order_status": ["what is the status of order", "check my order status", "track my order"],
}


def _tokenize(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9']+", text.lower()))


def score_intent(text: str) -> tuple[str, float]:
    lower = text.lower().strip()
    for intent, phrases in EXPLICIT_INTENT.items():
        if any(p in lower for p in phrases):
            return intent, 0.98
    if re.search(r"\bord\s*-?\s*\d+", lower):
        return "order_status", 0.95
    tokens = _tokenize(text)
    if not tokens:
        return "greeting", 0.4
    hits: Counter = Counter()
    for intent, words in INTENT_KEYWORDS.items():
        for w in words:
            if " " in w:
                if w in lower:
                    hits[intent] += 2
            elif w in tokens:
                hits[intent] += 1
    if not hits:
        return "unknown", 0.2
    best, count = hits.most_common(1)[0]
    return best, _HIT_CONFIDENCE.get(count, 0.95)


def retrieve(query: str, docs: List[Dict[str, Any]], max_sources: int = 3) -> List[Tuple[float, Dict[str, Any]]]:
    q_tokens = _tokenize(query)
    scored = []
    for doc in docs:
        b_tokens = _tokenize(doc["body"])
        t_tokens = _tokenize(doc["title"])
        overlap = len(q_tokens & b_tokens)
        title_boost = len(q_tokens & t_tokens) * 0.5
        score = overlap + title_boost
        if score > 0:
            scored.append((score, doc))
    scored.sort(key=lambda x: x[0], reverse=True)
    return scored[:max_sources]


class SupportAgent:
    def __init__(self, store: Store, cfg: Settings):
        self.store = store
        self.cfg = cfg

    def handle_message(self, msg: m.MessageIn) -> m.AgentReply:
        t0 = time.time()
        
        # 1. Security & Guardrails
        is_safe, reason = check_prompt_injection(msg.text)
        if not is_safe:
            return m.AgentReply(
                conversation_id=msg.conversation_id or "sec-block",
                reply="I cannot process this request due to enterprise safety and prompt integrity guidelines.",
                intent="security_refusal",
                confidence=1.0,
                action_taken="blocked_by_guardrails",
            )

        # 2. Get or create conversation session
        conv = self.store.get_or_create_conversation(msg.sender, msg.channel, msg.conversation_id)
        cid = conv["conversation_id"]

        # Append customer message & update window
        self.store.append_message(cid, "user", redact_pii(msg.text))
        window_active = self.store.is_window_active(msg.sender)

        # 3. Intent scoring
        intent, conf = score_intent(msg.text)
        sources_out: List[m.Source] = []
        action_taken: Optional[str] = None
        handed_to_human = False
        reply_text = ""
        pool_to_use = "balanced"

        # Check opt-out
        if intent == "broadcast_optout":
            self.store.opt_out(msg.sender)
            reply_text = "You have been unsubscribed from all promotional updates. Reply START or OPTIN anytime to re-enable."
            action_taken = "opted_out"
            pool_to_use = "ultra-fast"

        # Deterministic human handoff triggers
        elif intent == "human":
            handed_to_human = True
            summary = f"Customer explicitly requested live agent assistance regarding: '{msg.text[:120]}'"
            self.store.set_conversation_status(cid, "handed_off", summary)
            reply_text = "I am transferring you to a human support specialist. A representative has received your transcript and will join this WhatsApp chat shortly."
            action_taken = "handed_off_to_human"
            pool_to_use = "high-reasoning"

        # Order status action lookup
        elif intent == "order_status":
            m_ord = re.search(r"\b(ord\s*-?\s*\d+)\b", msg.text, re.IGNORECASE)
            if m_ord:
                ord_id = m_ord.group(1).upper().replace(" ", "")
                if not ord_id.startswith("ORD-"):
                    ord_id = f"ORD-{ord_id.replace('ORD', '')}"
                ord_data = self.store.get_order(ord_id)
                if ord_data:
                    reply_text = f"Order {ord_data['order_id']} is currently {ord_data['status'].replace('_', ' ')}. Estimated delivery is {ord_data['estimated_delivery']} (Items: {', '.join(ord_data['items'])})."
                    self.store.set_memory(msg.sender, "last_order", ord_data["order_id"])
                    action_taken = f"order_lookup_{ord_data['order_id']}"
                else:
                    reply_text = f"I could not find an order with ID {ord_id}. Please double check the order number or ask to speak to an agent."
                    action_taken = "order_not_found"
            else:
                reply_text = "Please provide your order ID (for example, ORD-1001) so I can fetch live tracking details for you."
            pool_to_use = "ultra-fast"

        # Complaint action
        elif intent == "complaint":
            ticket = self.store.create_complaint(
                customer_id=msg.sender,
                category="damaged_or_issue",
                priority="high",
                description=msg.text,
                channel=msg.channel,
            )
            reply_text = f"I have logged priority complaint ticket {ticket['ticket_id']}. Our support operations team will inspect this within 12 hours. A replacement or refund will be initiated if applicable."
            action_taken = "complaint_registered"
            pool_to_use = "high-reasoning"

        # Booking intent
        elif intent == "booking":
            reply_text = "To book a consultation, please tell us your preferred date (YYYY-MM-DD), time (HH:MM), and service (Dental check-up, Nutrition consultation, etc.), or visit our booking portal."
            pool_to_use = "balanced"

        # RAG Knowledge retrieval
        else:
            all_kb = self.store.search_knowledge()
            hits = retrieve(msg.text, all_kb, self.cfg.knowledge_max_sources)
            if hits:
                best_score, best_doc = hits[0]
                reply_text = best_doc["body"]
                for sc, doc in hits:
                    sources_out.append(m.Source(
                        id=doc["id"],
                        title=doc["title"],
                        category=doc["category"],
                        snippet=doc["body"][:160] + "...",
                    ))
                pool_to_use = "balanced"
            else:
                reply_text = "I'm sorry, I don't have verified company documentation to answer that question. Would you like me to connect you with a live human representative?"
                pool_to_use = "ultra-fast"

        # Model routing & spend tracking
        router_res = global_router.execute_call(tenant_id="default", pool=pool_to_use, prompt=msg.text)

        # Record agent reply into persistent store
        self.store.append_message(cid, "assistant", reply_text, {
            "intent": intent,
            "confidence": conf,
            "model_used": router_res["model_id"],
            "cost_usd": router_res["cost_usd"],
        })

        return m.AgentReply(
            conversation_id=cid,
            reply=reply_text,
            intent=intent,
            confidence=conf,
            sources=sources_out,
            memory_used=[m["key"] for m in self.store.get_memory(msg.sender)],
            action_taken=action_taken,
            handed_to_human=handed_to_human,
            window_active=window_active,
            model_used=router_res["model_id"],
            latency_ms=router_res["latency_ms"],
            cost_usd=router_res["cost_usd"],
        )
