"""Tests for Admin Endpoints: stats, model budgets, and configuration."""

from __future__ import annotations


def test_admin_stats(client):
    r = client.get("/api/v1/admin/stats")
    assert r.status_code == 200
    data = r.json()
    assert "total_conversations" in data
    assert "open_complaints" in data
    assert "active_bookings" in data
    assert "window_enforcement_enabled" in data


def test_admin_models(client):
    r = client.get("/api/v1/admin/models")
    assert r.status_code == 200
    data = r.json()
    assert "pools" in data
    assert "ultra-fast" in data["pools"]
    assert "offline" in data["pools"]
    assert "ledger" in data


def test_admin_settings(client):
    r = client.get("/api/v1/admin/settings")
    assert r.status_code == 200
    data = r.json()
    assert data["app_name"]
    assert data["enforce_24h_window"] is True
    assert data["session_timeout_hours"] == 24
