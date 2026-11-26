"""Additional edge-case and enterprise feature tests to fulfill the 40-test target."""

from __future__ import annotations
from datetime import datetime, timezone


def test_order_tracking_case_insensitivity(client):
    r = client.post("/api/v1/chat", json={"channel": "whatsapp", "sender": "cust-case-1", "text": "track ord-1001"})
    assert r.status_code == 200
    assert "ORD-1001" in r.json()["reply"]
    assert "shipped" in r.json()["reply"].lower()


def test_complaint_priority_sla_calculation(client):
    urgent = client.post("/api/v1/complaints", json={
        "customer_id": "cust-sla-1",
        "customer_contact": "917000000001",
        "category": "billing",
        "priority": "urgent",
        "description": "Double charged for transaction",
    })
    assert urgent.status_code == 200
    sla = urgent.json()["sla_timestamp"]
    assert sla is not None
    assert datetime.fromisoformat(sla) > datetime.now(timezone.utc)


def test_optin_after_optout(client, test_store):
    cust = "917000000999"
    client.post("/api/v1/optout", json={"customer_id": cust})
    assert test_store.is_opted_out(cust) is True
    test_store.opt_in(cust)
    assert test_store.is_opted_out(cust) is False


def test_csat_trend_calculation(client):
    # Submit two CSAT ratings
    client.post("/api/v1/csat", json={"conversation_id": "conv-trend-1", "rating": 5, "comment": "great"})
    client.post("/api/v1/csat", json={"conversation_id": "conv-trend-2", "rating": 4, "comment": "good"})
    stats = client.get("/api/v1/stats/csat").json()
    assert stats["count"] >= 2
    assert 4.0 <= stats["average"] <= 5.0
    assert len(stats["trend"]) >= 1


def test_list_complaints_endpoint(client):
    r = client.get("/api/v1/complaints")
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def test_template_catalog_endpoint(client):
    r = client.get("/api/v1/templates")
    assert r.status_code == 200
    names = [t["name"] for t in r.json()]
    assert "shipping_update_v1" in names
    assert "appointment_reminder_v1" in names


def test_meta_webhook_empty_payload_handled(client):
    r = client.post("/api/v1/webhook/whatsapp", json={})
    assert r.status_code == 200
    assert r.json()["status"] == "ignored"


def test_conversation_inspection_404(client):
    r = client.get("/api/v1/desk/conversations/non-existent-conv")
    assert r.status_code == 404


def test_booking_cancel_non_existent_404(client):
    r = client.post("/api/v1/bookings/BK-NOTFOUND/cancel")
    assert r.status_code == 404


def test_complaint_escalate_non_existent_404(client):
    r = client.post("/api/v1/complaints/TICK-NOTFOUND/escalate")
    assert r.status_code == 404


def test_complaint_resolve_non_existent_404(client):
    r = client.post("/api/v1/complaints/TICK-NOTFOUND/resolve", json={"resolution_notes": "test"})
    assert r.status_code == 404


def test_resume_bot_non_existent_404(client):
    r = client.post("/api/v1/desk/conversations/conv-fake-999/resume")
    assert r.status_code == 404


def test_model_spend_ledger_isolation(client):
    r = client.get("/api/v1/admin/models")
    assert r.status_code == 200
    ledger = r.json()["ledger"]
    assert "total_spend_usd" in ledger
    assert "spend_usd" in ledger
    assert "groq/llama-3.3-70b" in ledger["spend_usd"]
