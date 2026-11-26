"""services/ai_router.py — 5-Pool Dynamic Model Budget Router for WapiDesk V2."""

from __future__ import annotations
import time
from dataclasses import dataclass
from typing import Any, Dict, List, Optional


@dataclass
class ModelSpec:
    id: str
    pool: str
    display_name: str
    cost_per_1k_input_usd: float
    cost_per_1k_output_usd: float
    monthly_budget_usd: float


DEFAULT_MODELS: Dict[str, ModelSpec] = {
    "groq/llama-3.3-70b": ModelSpec("groq/llama-3.3-70b", "ultra-fast", "Llama 3.3 70B (Fast Intent Router)", 0.00059, 0.00079, 50.0),
    "openai/gpt-4o-mini": ModelSpec("openai/gpt-4o-mini", "balanced", "GPT-4o Mini (Customer Care Agent)", 0.00015, 0.00060, 100.0),
    "anthropic/claude-3-5-sonnet": ModelSpec("anthropic/claude-3-5-sonnet", "high-reasoning", "Claude 3.5 Sonnet (Dispute Escalations)", 0.00300, 0.01500, 200.0),
    "google/gemini-2.0-flash": ModelSpec("google/gemini-2.0-flash", "economy", "Gemini 2.0 Flash (Broadcast Generator)", 0.00010, 0.00040, 40.0),
    "local/qwen2.5": ModelSpec("local/qwen2.5", "offline", "Qwen 2.5 14B (Local Air-Gapped Mode)", 0.0, 0.0, 0.0)
}

DEFAULT_POOLS: Dict[str, List[str]] = {
    "ultra-fast": ["groq/llama-3.3-70b"],
    "balanced": ["openai/gpt-4o-mini"],
    "high-reasoning": ["anthropic/claude-3-5-sonnet"],
    "economy": ["google/gemini-2.0-flash"],
    "offline": ["local/qwen2.5"]
}


class ModelSpendLedger:
    def __init__(self):
        self.spend_usd: Dict[str, float] = {m: 0.0 for m in DEFAULT_MODELS}
        self.call_count: Dict[str, int] = {m: 0 for m in DEFAULT_MODELS}

    def record_usage(self, model_id: str, cost: float):
        if model_id in self.spend_usd:
            self.spend_usd[model_id] += cost
            self.call_count[model_id] += 1

    def get_summary(self) -> Dict[str, Any]:
        return {
            "spend_usd": {k: round(v, 6) for k, v in self.spend_usd.items()},
            "call_count": self.call_count,
            "total_spend_usd": round(sum(self.spend_usd.values()), 6),
            "total_calls": sum(self.call_count.values())
        }


class FivePoolBudgetRouter:
    def __init__(self):
        self.registry = DEFAULT_MODELS.copy()
        self.pools = DEFAULT_POOLS.copy()
        self.ledger = ModelSpendLedger()
        self.tenant_hard_caps: Dict[str, float] = {"default": 150.0}
        self.tenant_current_spend: Dict[str, float] = {"default": 0.0}

    def resolve_model(self, tenant_id: str, requested_pool: str = "balanced") -> ModelSpec:
        spend = self.tenant_current_spend.get(tenant_id, 0.0)
        cap = self.tenant_hard_caps.get(tenant_id, 150.0)
        
        # Hard cap circuit breaker -> failover to local offline model
        if spend >= cap:
            return self.registry["local/qwen2.5"]

        candidates = self.pools.get(requested_pool, self.pools["balanced"])
        spec = self.registry.get(candidates[0], self.registry["openai/gpt-4o-mini"])

        if spec.monthly_budget_usd > 0 and self.ledger.spend_usd.get(spec.id, 0.0) >= spec.monthly_budget_usd:
            return self.registry["local/qwen2.5"]

        return spec

    def execute_call(self, tenant_id: str = "default", pool: str = "balanced", prompt: str = "") -> Dict[str, Any]:
        t0 = time.time()
        spec = self.resolve_model(tenant_id, pool)

        tokens_in = max(10, len(prompt.split()) * 2)
        tokens_out = 80
        cost = (tokens_in / 1000.0) * spec.cost_per_1k_input_usd + (tokens_out / 1000.0) * spec.cost_per_1k_output_usd

        self.ledger.record_usage(spec.id, cost)
        self.tenant_current_spend[tenant_id] = self.tenant_current_spend.get(tenant_id, 0.0) + cost
        duration_ms = round((time.time() - t0) * 1000.0 + 15.0, 2)

        return {
            "model_id": spec.id,
            "pool": spec.pool,
            "cost_usd": round(cost, 6),
            "tokens_used": tokens_in + tokens_out,
            "latency_ms": duration_ms
        }


global_router = FivePoolBudgetRouter()
