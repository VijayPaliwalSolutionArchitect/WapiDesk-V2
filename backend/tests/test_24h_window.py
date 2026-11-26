"""Tests for Meta WhatsApp 24-Hour Customer Messaging Window State Machine."""

from __future__ import annotations


def test_inbound_message_opens_24h_window(client):
    r = client.post("/api/v1/chat", json={
        "channel": "whatsapp",
        "sender": "917000000123",
        "text": "Hello, I want to know about shipping"
    })
    assert r.status_code == 200
    assert r.json()["window_active"] is True


def test_expired_window_and_hsm_template_reactivation(client, test_store):
    customer = "917000000456"
    
    # 1. Start a session
    client.post("/api/v1/chat", json={"channel": "whatsapp", "sender": customer, "text": "Hi"})
    assert test_store.is_window_active(customer) is True

    # 2. Force expire the 24-hour window
    test_store.expire_window_for_testing(customer)
    assert test_store.is_window_active(customer) is False

    # 3. Sending an unapproved template fails
    bad_tmpl = client.post("/api/v1/templates/send", json={
        "customer_id": customer,
        "template_name": "unapproved_spam_v9",
        "parameters": {}
    })
    assert bad_tmpl.status_code == 404

    # 4. Sending a pre-approved HSM template succeeds and re-opens the 24-hr session window
    good_tmpl = client.post("/api/v1/templates/send", json={
        "customer_id": customer,
        "template_name": "shipping_update_v1",
        "parameters": {"1": "Vijay", "2": "ORD-1001", "3": "https://track.bluedart.example"}
    })
    assert good_tmpl.status_code == 200
    res = good_tmpl.json()
    assert res["success"] is True
    assert res["window_opened"] is True
    assert test_store.is_window_active(customer) is True
