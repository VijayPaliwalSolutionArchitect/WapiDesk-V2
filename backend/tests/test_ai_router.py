"""Tests for the 5-Pool Dynamic AI Model Budget Router."""

from __future__ import annotations
from app.ai_router import global_router


def test_model_resolution_pools():
    fast = global_router.resolve_model("default", "ultra-fast")
    assert fast.id == "groq/llama-3.3-70b"

    balanced = global_router.resolve_model("default", "balanced")
    assert balanced.id == "openai/gpt-4o-mini"

    reasoning = global_router.resolve_model("default", "high-reasoning")
    assert reasoning.id == "anthropic/claude-3-5-sonnet"

    offline = global_router.resolve_model("default", "offline")
    assert offline.id == "local/qwen2.5"
    assert offline.cost_per_1k_input_usd == 0.0


def test_spend_ledger_recording():
    initial_spend = global_router.ledger.get_summary()["total_spend_usd"]
    res = global_router.execute_call(tenant_id="default", pool="ultra-fast", prompt="Track my order ORD-1001 please")
    assert res["model_id"] == "groq/llama-3.3-70b"
    assert res["cost_usd"] > 0.0
    new_spend = global_router.ledger.get_summary()["total_spend_usd"]
    assert new_spend >= initial_spend


def test_hard_cap_offline_fallback():
    # Force tenant spend over cap
    global_router.tenant_hard_caps["tenant-capped"] = 10.0
    global_router.tenant_current_spend["tenant-capped"] = 15.0

    model = global_router.resolve_model("tenant-capped", "high-reasoning")
    # Must fallback to local air-gapped zero-cost model
    assert model.id == "local/qwen2.5"
