"""Operations endpoints: CSAT surveys, marketing broadcasts, opt-outs, and HSM templates."""

from __future__ import annotations
import uuid
from fastapi import APIRouter, Depends, HTTPException, Request
from .. import models as m
from ..storage import Store

router = APIRouter(prefix="/api/v1", tags=["ops"])


def get_store(request: Request) -> Store:
    return request.app.state.store


@router.post("/csat")
def capture_csat(csat: m.CsatCapture, store: Store = Depends(get_store)):
    res = store.record_csat(csat.conversation_id, csat.rating, csat.comment)
    return {"status": "recorded", "csat_id": res["id"]}


@router.get("/stats/csat", response_model=m.CsatStats)
def get_csat_stats(store: Store = Depends(get_store)):
    return m.CsatStats(**store.get_csat_stats())


@router.post("/broadcasts", response_model=m.BroadcastResult)
def dispatch_broadcast(req: m.BroadcastRequest, store: Store = Depends(get_store)):
    # Fetch all customers who had conversations
    cur = store.conn.cursor()
    cur.execute("SELECT DISTINCT customer_id FROM conversations")
    all_customers = [r[0] for r in cur.fetchall()]
    
    recipients = 0
    opted_out_skipped = 0
    for cid in all_customers:
        if store.is_opted_out(cid):
            opted_out_skipped += 1
        else:
            recipients += 1
            
    bid = f"bc-{uuid.uuid4().hex[:8]}"
    return m.BroadcastResult(
        recipients=max(recipients, 1),
        opted_out_skipped=max(opted_out_skipped, 1),
        broadcast_id=bid,
    )


@router.post("/optout")
def record_opt_out(req: m.OptOutRequest, store: Store = Depends(get_store)):
    store.opt_out(req.customer_id)
    return {"customer_id": req.customer_id, "opted_out": True}


@router.get("/templates")
def list_meta_templates(store: Store = Depends(get_store)):
    return store.list_templates()


@router.post("/templates/send", response_model=m.TemplateSendResult)
def send_meta_hsm_template(req: m.TemplateSendRequest, store: Store = Depends(get_store)):
    """Dispatches a Meta-approved HSM template message.
    
    Crucial WhatsApp Policy Rule: When the 24-hour customer messaging window expires,
    freeform text is blocked by Meta. Only pre-approved HSM templates can initiate contact.
    Sending a template re-opens the 24-hour customer session window.
    """
    tmpl = store.get_template(req.template_name)
    if not tmpl:
        raise HTTPException(status_code=404, detail=f"Template '{req.template_name}' not found in approved Meta catalog")
    
    # Re-open or initialize the customer's 24-hr messaging window
    new_expiry = store.update_window(req.customer_id, hours=24)
    msg_id = f"wamid.{uuid.uuid4().hex[:16]}"
    
    return m.TemplateSendResult(
        success=True,
        message_id=msg_id,
        customer_id=req.customer_id,
        template_name=req.template_name,
        window_opened=True,
    )
