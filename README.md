# 📱 WapiDesk V2 — WhatsApp Customer Care Hub & Multi-Agent Desk

[![CI](https://github.com/VijayPaliwalSolutionArchitect/WapiDesk-V2/actions/workflows/ci.yml/badge.svg)](https://github.com/VijayPaliwalSolutionArchitect/WapiDesk-V2/actions/workflows/ci.yml)
[![Tests: 40 Passed](https://img.shields.io/badge/tests-40%20passed-brightgreen.svg)](#)
[![Meta WhatsApp API](https://img.shields.io/badge/Meta-WhatsApp%20Cloud%20API-25D366.svg)](#)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](#)
[![React 18](https://img.shields.io/badge/react-18.3-61dafb.svg)](#)

> **Enterprise WhatsApp Customer Care Platform:** Fully compliant with Meta's official WhatsApp Business Cloud API policies, enforcing 24-hour messaging windows, deterministic live-agent handoff, 5-pool dynamic model budget routing, and DPDP 2023 / GDPR privacy governance.

---

## 🌟 Key Capabilities

* **Meta WhatsApp Cloud API Compliance:** Webhook challenge handshake, multi-turn payload parsing, and HMAC-SHA256 signature verification.
* **24-Hour Messaging Window State Machine:** Tracks customer session windows. Automatically blocks unauthorized freeform outbound messages past 24 hours and mandates pre-approved Meta HSM templates.
* **Deterministic Live-Agent Handoff:** Replaces arbitrary sentiment thresholds with explicit keywords (`"talk to a human"`, `"agent"`, `"representative"`) and 2-consecutive failure fallbacks, generating structured briefing cards for human agents.
* **5-Pool AI Model Budget Router:** Real-time cost allocation across Groq Llama 3.3 70B, GPT-4o Mini, Claude 3.5 Sonnet, Gemini 2.0 Flash, and local air-gapped Qwen 2.5 14B failover.
* **Action Engine:** Real-time order status tracking (`ORD-1001`), appointment bookings, and complaint ticketing with SLA countdowns.
* **DPDP 2023 Compliance:** Automatic PII scrubbing (phone, PAN, Aadhaar) in audit logs, plus one-click Right-to-be-Forgotten customer memory deletion.

---

## 🚀 Quick Start

### 1. Backend Service (Port :8094)
```bash
cd backend
python -m pip install -r requirements.txt  # Or install pytest httpx fastapi uvicorn pydantic pydantic-settings
python -m uvicorn app.main:app --port 8094 --reload
```

### 2. Frontend Workstation (Port :5176)
```bash
cd frontend
npm install
npm run dev
```

### 3. Run Automated 40-Test Suite & Hard Evals Gate
```bash
cd backend
python -m pytest tests/ -v
python ../evals/run_evals.py
```

---

## 🏗️ Architecture

```mermaid
flowchart TD
    Customer["WhatsApp User (+91...)"] --> Meta["Meta WhatsApp Cloud API (BSP)"]
    Meta --> Webhook["FastAPI Ingress (/api/v1/webhook/whatsapp)"]
    Webhook --> Guardrails["DPDP 2023 PII Masking & Injection Filter"]
    Guardrails --> Window["24-Hour Session State Machine"]
    Window --> Router["5-Pool Dynamic AI Model Router"]
    Router --> Brain["Intent Scorer & RAG Citation Engine"]
    Brain --> Store[("SQLite WAL Persistent Store (wapidesk.db)")]
    Brain --> HandoffDesk["Live Agent Console (React 18 / :5176)"]
```

---

*Authored by Vijay Paliwal · Solution Architect & Lead Developer*
