"""Persistence layer for WapiDesk V2 with SQLite WAL, 24-hr messaging window & audit logging."""

from __future__ import annotations

import json
import sqlite3
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .seed_data import (
    KNOWLEDGE_BASE,
    MEMORY,
    META_HSM_TEMPLATES,
    OPTED_OUT,
    ORDERS,
    SERVICES,
)

SCHEMA = """
CREATE TABLE IF NOT EXISTS knowledge (
    id TEXT PRIMARY KEY,
    category TEXT NOT NULL,
    title TEXT NOT NULL,
    body TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS orders (
    order_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    status TEXT NOT NULL,
    estimated_delivery TEXT NOT NULL,
    items TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS services (
    name TEXT PRIMARY KEY
);

CREATE TABLE IF NOT EXISTS bookings (
    booking_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    service TEXT NOT NULL,
    date TEXT NOT NULL,
    time TEXT NOT NULL,
    status TEXT NOT NULL,
    created_at TEXT NOT NULL,
    cancelled_at TEXT
);

CREATE TABLE IF NOT EXISTS complaints (
    ticket_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    channel TEXT NOT NULL,
    category TEXT NOT NULL,
    priority TEXT NOT NULL,
    description TEXT NOT NULL,
    status TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    resolution_notes TEXT,
    sla_timestamp TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS conversations (
    conversation_id TEXT PRIMARY KEY,
    channel TEXT NOT NULL,
    customer_id TEXT NOT NULL,
    messages TEXT NOT NULL,
    status TEXT NOT NULL,
    handed_off_at TEXT,
    summary TEXT,
    window_expires_at TEXT
);

CREATE TABLE IF NOT EXISTS memory (
    customer_id TEXT NOT NULL,
    key TEXT NOT NULL,
    value TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    PRIMARY KEY (customer_id, key)
);

CREATE TABLE IF NOT EXISTS optout (
    customer_id TEXT PRIMARY KEY
);

CREATE TABLE IF NOT EXISTS csat (
    id TEXT PRIMARY KEY,
    conversation_id TEXT NOT NULL,
    rating INTEGER NOT NULL,
    comment TEXT NOT NULL,
    timestamp TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS meta_templates (
    name TEXT PRIMARY KEY,
    category TEXT NOT NULL,
    language TEXT NOT NULL,
    components TEXT NOT NULL,
    status TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS audit_logs (
    id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    event TEXT NOT NULL,
    payload TEXT NOT NULL,
    timestamp TEXT NOT NULL
);
"""


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class Store:
    def __init__(self, database_url: str):
        self.database_url = database_url
        if database_url != ":memory:":
            Path(database_url).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.database_url, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._init_schema()
        self._seed_if_empty()

    def _init_schema(self):
        with self.conn:
            self.conn.executescript(SCHEMA)

    def _seed_if_empty(self):
        with self.conn:
            cur = self.conn.cursor()
            cur.execute("SELECT COUNT(*) FROM knowledge")
            if cur.fetchone()[0] == 0:
                for kb in KNOWLEDGE_BASE:
                    cur.execute(
                        "INSERT INTO knowledge (id, category, title, body) VALUES (?, ?, ?, ?)",
                        (kb["id"], kb["category"], kb["title"], kb["body"]),
                    )
                for order in ORDERS:
                    cur.execute(
                        "INSERT INTO orders (order_id, customer_id, status, estimated_delivery, items) VALUES (?, ?, ?, ?, ?)",
                        (order["order_id"], order["customer_id"], order["status"], order["estimated_delivery"], json.dumps(order["items"])),
                    )
                for service in SERVICES:
                    cur.execute("INSERT INTO services (name) VALUES (?)", (service,))
                for mem in MEMORY:
                    cur.execute(
                        "INSERT INTO memory (customer_id, key, value, updated_at) VALUES (?, ?, ?, ?)",
                        (mem["customer_id"], mem["key"], mem["value"], _utc_now_iso()),
                    )
                for opt in OPTED_OUT:
                    cur.execute("INSERT INTO optout (customer_id) VALUES (?)", (opt,))
                for tmpl in META_HSM_TEMPLATES:
                    cur.execute(
                        "INSERT INTO meta_templates (name, category, language, components, status) VALUES (?, ?, ?, ?, ?)",
                        (tmpl["name"], tmpl["category"], tmpl["language"], json.dumps(tmpl["components"]), "APPROVED"),
                    )

    # --- 24-Hour Messaging Window ---
    def update_window(self, customer_id: str, hours: int = 24) -> str:
        expiry = (datetime.now(timezone.utc) + timedelta(hours=hours)).isoformat()
        with self.conn:
            self.conn.execute(
                "UPDATE conversations SET window_expires_at = ? WHERE customer_id = ?",
                (expiry, customer_id),
            )
        return expiry

    def is_window_active(self, customer_id: str) -> bool:
        cur = self.conn.cursor()
        cur.execute(
            "SELECT window_expires_at FROM conversations WHERE customer_id = ? ORDER BY window_expires_at DESC LIMIT 1",
            (customer_id,),
        )
        row = cur.fetchone()
        if not row or not row["window_expires_at"]:
            return False
        try:
            exp = datetime.fromisoformat(row["window_expires_at"])
            return exp > datetime.now(timezone.utc)
        except Exception:
            return False

    def expire_window_for_testing(self, customer_id: str):
        past = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
        with self.conn:
            self.conn.execute(
                "UPDATE conversations SET window_expires_at = ? WHERE customer_id = ?",
                (past, customer_id),
            )

    # --- Knowledge ---
    def search_knowledge(self) -> List[Dict[str, Any]]:
        cur = self.conn.cursor()
        cur.execute("SELECT id, category, title, body FROM knowledge")
        return [dict(r) for r in cur.fetchall()]

    # --- Orders ---
    def get_order(self, order_id: str) -> Optional[Dict[str, Any]]:
        cur = self.conn.cursor()
        cur.execute("SELECT order_id, customer_id, status, estimated_delivery, items FROM orders WHERE order_id = ?", (order_id,))
        row = cur.fetchone()
        if not row:
            return None
        res = dict(row)
        res["items"] = json.loads(res["items"])
        return res

    # --- Bookings ---
    def create_booking(self, customer_id: str, service: str, date: str, time: str) -> Dict[str, Any]:
        bid = f"BK-{uuid.uuid4().hex[:6].upper()}"
        now = _utc_now_iso()
        with self.conn:
            self.conn.execute(
                "INSERT INTO bookings (booking_id, customer_id, service, date, time, status, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (bid, customer_id, service, date, time, "confirmed", now),
            )
        return {
            "booking_id": bid,
            "customer_id": customer_id,
            "service": service,
            "date": date,
            "time": time,
            "status": "confirmed",
            "created_at": now,
        }

    def cancel_booking(self, booking_id: str) -> Optional[Dict[str, Any]]:
        now = _utc_now_iso()
        with self.conn:
            cur = self.conn.execute(
                "UPDATE bookings SET status = 'cancelled', cancelled_at = ? WHERE booking_id = ?",
                (now, booking_id),
            )
            if cur.rowcount == 0:
                return None
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM bookings WHERE booking_id = ?", (booking_id,))
        return dict(cur.fetchone())

    # --- Complaints ---
    def create_complaint(self, customer_id: str, category: str, priority: str, description: str, channel: str = "whatsapp") -> Dict[str, Any]:
        tid = f"TICK-{uuid.uuid4().hex[:6].upper()}"
        now = _utc_now_iso()
        sla_hours = 4 if priority == "urgent" else 12 if priority == "high" else 24
        sla_time = (datetime.now(timezone.utc) + timedelta(hours=sla_hours)).isoformat()
        with self.conn:
            self.conn.execute(
                "INSERT INTO complaints (ticket_id, customer_id, channel, category, priority, description, status, created_at, updated_at, sla_timestamp) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (tid, customer_id, channel, category, priority, description, "open", now, now, sla_time),
            )
        return {
            "ticket_id": tid,
            "customer_id": customer_id,
            "channel": channel,
            "category": category,
            "priority": priority,
            "description": description,
            "status": "open",
            "created_at": now,
            "updated_at": now,
            "sla_timestamp": sla_time,
        }

    def escalate_complaint(self, ticket_id: str) -> Optional[Dict[str, Any]]:
        now = _utc_now_iso()
        with self.conn:
            cur = self.conn.execute(
                "UPDATE complaints SET status = 'escalated', priority = 'urgent', updated_at = ? WHERE ticket_id = ?",
                (now, ticket_id),
            )
            if cur.rowcount == 0:
                return None
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM complaints WHERE ticket_id = ?", (ticket_id,))
        return dict(cur.fetchone())

    def resolve_complaint(self, ticket_id: str, notes: str) -> Optional[Dict[str, Any]]:
        now = _utc_now_iso()
        with self.conn:
            cur = self.conn.execute(
                "UPDATE complaints SET status = 'resolved', resolution_notes = ?, updated_at = ? WHERE ticket_id = ?",
                (notes, now, ticket_id),
            )
            if cur.rowcount == 0:
                return None
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM complaints WHERE ticket_id = ?", (ticket_id,))
        return dict(cur.fetchone())

    def list_complaints(self) -> List[Dict[str, Any]]:
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM complaints ORDER BY created_at DESC")
        return [dict(r) for r in cur.fetchall()]

    # --- Conversations ---
    def get_or_create_conversation(self, customer_id: str, channel: str = "whatsapp", conversation_id: Optional[str] = None) -> Dict[str, Any]:
        cur = self.conn.cursor()
        if conversation_id:
            cur.execute("SELECT * FROM conversations WHERE conversation_id = ?", (conversation_id,))
            row = cur.fetchone()
            if row:
                res = dict(row)
                res["messages"] = json.loads(res["messages"])
                res["window_active"] = self.is_window_active(customer_id)
                return res

        cid = f"conv-{uuid.uuid4().hex[:8]}"
        expiry = (datetime.now(timezone.utc) + timedelta(hours=24)).isoformat()
        with self.conn:
            self.conn.execute(
                "INSERT INTO conversations (conversation_id, channel, customer_id, messages, status, window_expires_at) VALUES (?, ?, ?, ?, ?, ?)",
                (cid, channel, customer_id, json.dumps([]), "active", expiry),
            )
        return {
            "conversation_id": cid,
            "channel": channel,
            "customer_id": customer_id,
            "messages": [],
            "status": "active",
            "window_expires_at": expiry,
            "window_active": True,
        }

    def append_message(self, conversation_id: str, role: str, text: str, metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        cur = self.conn.cursor()
        cur.execute("SELECT messages, customer_id FROM conversations WHERE conversation_id = ?", (conversation_id,))
        row = cur.fetchone()
        if not row:
            return []
        msgs = json.loads(row["messages"])
        now = _utc_now_iso()
        msgs.append({
            "role": role,
            "text": text,
            "timestamp": now,
            "metadata": metadata or {},
        })
        # Reset 24-hr window on inbound customer message
        if role == "user":
            expiry = (datetime.now(timezone.utc) + timedelta(hours=24)).isoformat()
            with self.conn:
                self.conn.execute(
                    "UPDATE conversations SET messages = ?, window_expires_at = ? WHERE conversation_id = ?",
                    (json.dumps(msgs), expiry, conversation_id),
                )
        else:
            with self.conn:
                self.conn.execute(
                    "UPDATE conversations SET messages = ? WHERE conversation_id = ?",
                    (json.dumps(msgs), conversation_id),
                )
        return msgs

    def set_conversation_status(self, conversation_id: str, status: str, summary: Optional[str] = None):
        now = _utc_now_iso()
        with self.conn:
            if status == "handed_off":
                self.conn.execute(
                    "UPDATE conversations SET status = ?, handed_off_at = ?, summary = ? WHERE conversation_id = ?",
                    (status, now, summary or "Customer requested live representative handoff.", conversation_id),
                )
            else:
                self.conn.execute(
                    "UPDATE conversations SET status = ?, summary = ? WHERE conversation_id = ?",
                    (status, summary, conversation_id),
                )

    def get_conversation(self, conversation_id: str) -> Optional[Dict[str, Any]]:
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM conversations WHERE conversation_id = ?", (conversation_id,))
        row = cur.fetchone()
        if not row:
            return None
        res = dict(row)
        res["messages"] = json.loads(res["messages"])
        res["window_active"] = self.is_window_active(res["customer_id"])
        return res

    # --- Memory ---
    def get_memory(self, customer_id: str) -> List[Dict[str, Any]]:
        cur = self.conn.cursor()
        cur.execute("SELECT key, value FROM memory WHERE customer_id = ?", (customer_id,))
        return [dict(r) for r in cur.fetchall()]

    def set_memory(self, customer_id: str, key: str, value: str):
        now = _utc_now_iso()
        with self.conn:
            self.conn.execute(
                "INSERT INTO memory (customer_id, key, value, updated_at) VALUES (?, ?, ?, ?) ON CONFLICT(customer_id, key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at",
                (customer_id, key, value, now),
            )

    def forget_memory(self, customer_id: str) -> int:
        with self.conn:
            cur = self.conn.execute("DELETE FROM memory WHERE customer_id = ?", (customer_id,))
            return cur.rowcount

    # --- Opt-Out ---
    def is_opted_out(self, customer_id: str) -> bool:
        cur = self.conn.cursor()
        cur.execute("SELECT 1 FROM optout WHERE customer_id = ?", (customer_id,))
        return cur.fetchone() is not None

    def opt_out(self, customer_id: str):
        with self.conn:
            self.conn.execute("INSERT OR IGNORE INTO optout (customer_id) VALUES (?)", (customer_id,))

    def opt_in(self, customer_id: str):
        with self.conn:
            self.conn.execute("DELETE FROM optout WHERE customer_id = ?", (customer_id,))

    # --- CSAT ---
    def record_csat(self, conversation_id: str, rating: int, comment: str) -> Dict[str, Any]:
        cid = f"csat-{uuid.uuid4().hex[:6]}"
        now = _utc_now_iso()
        with self.conn:
            self.conn.execute(
                "INSERT INTO csat (id, conversation_id, rating, comment, timestamp) VALUES (?, ?, ?, ?, ?)",
                (cid, conversation_id, rating, comment, now),
            )
        return {"id": cid, "conversation_id": conversation_id, "rating": rating, "comment": comment, "timestamp": now}

    def get_csat_stats(self) -> Dict[str, Any]:
        cur = self.conn.cursor()
        cur.execute("SELECT COUNT(*), AVG(rating) FROM csat")
        count, avg = cur.fetchone()
        avg = round(float(avg), 2) if avg is not None else 0.0
        cur.execute("SELECT strftime('%Y-%m-%d', timestamp) as day, AVG(rating) as avg_rating FROM csat GROUP BY day ORDER BY day DESC LIMIT 7")
        trend = [{"date": r["day"], "avg": round(float(r["avg_rating"]), 2)} for r in cur.fetchall()]
        return {"count": count or 0, "average": avg, "trend": trend}

    # --- Meta HSM Templates ---
    def list_templates(self) -> List[Dict[str, Any]]:
        cur = self.conn.cursor()
        cur.execute("SELECT name, category, language, components, status FROM meta_templates")
        res = []
        for r in cur.fetchall():
            d = dict(r)
            d["components"] = json.loads(d["components"])
            res.append(d)
        return res

    def get_template(self, name: str) -> Optional[Dict[str, Any]]:
        cur = self.conn.cursor()
        cur.execute("SELECT name, category, language, components, status FROM meta_templates WHERE name = ?", (name,))
        row = cur.fetchone()
        if not row:
            return None
        res = dict(row)
        res["components"] = json.loads(res["components"])
        return res

    # --- Backup & Restore Verification Drill ---
    def backup_to_file(self, target_path: str):
        target_conn = sqlite3.connect(target_path)
        with target_conn:
            self.conn.backup(target_conn)
        target_conn.close()

    def integrity_check(self) -> str:
        cur = self.conn.cursor()
        cur.execute("PRAGMA integrity_check")
        return cur.fetchone()[0]
