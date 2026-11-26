# 📱 WapiDesk V2 — Capabilities & Features Handbook

**System Version:** 2.0.0 · **Target Ports:** Backend `:8094` | Frontend `:5176`  
**License:** Enterprise Sovereign · **Author:** Vijay Paliwal

---

## 1. Executive Overview

WapiDesk V2 is an enterprise-grade WhatsApp customer support hub and multi-agent desk. It connects directly with Meta WhatsApp Cloud API (BSP), enforcing Meta's strict 24-hour customer messaging window, automated HSM template messaging, deterministic live agent handoff, and full DPDP 2023 / GDPR compliance.

---

## 2. Core Functional Pillars

### 2.1 Meta WhatsApp Cloud API Compliance
* **Handshake Verification:** Handles `GET /api/v1/webhook/whatsapp` challenge responses (`hub.challenge`, `hub.verify_token`).
* **Inbound Payload Ingestion:** Processes multi-turn WhatsApp JSON payloads, extracts sender phone numbers, and routes text to the agent.
* **24-Hour Messaging Window State Machine:** Automatically opens a 24-hour window upon customer contact. If the customer does not interact within 24 hours, freeform text is blocked, requiring a pre-approved HSM template to re-initiate contact.
* **Pre-Approved HSM Template Dispatcher:** Dispatches approved utility, service, or authentication templates (e.g., `shipping_update_v1`, `appointment_reminder_v1`).

### 2.2 Deterministic Human Handoff Engine
* Replaces subjective sentiment thresholds with deterministic keyword triggers:
  * `"talk to a human"`, `"agent"`, `"representative"`, `"real person"`, `"need a human"`.
* Creates a structured **Handoff Briefing Card** with customer history, transcript, issue category, and suggested resolution steps.
* Live Agent Console enables human agents to inspect transcripts, claim tickets, resolve complaints, and resume automated bot operations.

### 2.3 5-Pool Dynamic AI Model Budget Router
1. **Ultra-Fast (`groq/llama-3.3-70b`):** Fast intent detection and auto-replies ($0.00059 / 1k input).
2. **Balanced (`openai/gpt-4o-mini`):** Conversational multi-turn support ($0.00015 / 1k input).
3. **High-Reasoning (`anthropic/claude-3-5-sonnet`):** Dispute escalation and complex triage ($0.00300 / 1k input).
4. **Economy (`google/gemini-2.0-flash`):** Broadcast copy generation ($0.00010 / 1k input).
5. **Offline Air-Gap (`local/qwen2.5`):** 100% zero-egress fallback model ($0.00 cost).

### 2.4 Privacy & Compliance (DPDP 2023 / GDPR)
* **Real-Time PII Scrubbing:** Masks PAN cards, Aadhaar numbers, and phone numbers in audit logs.
* **Right to be Forgotten:** `DELETE /api/v1/desk/memory/{customer_id}` immediately scrubs customer memory on demand.
* **Opt-Out Registry:** Inbound messages with `STOP` / `UNSUBSCRIBE` immediately exclude numbers from marketing broadcasts.
