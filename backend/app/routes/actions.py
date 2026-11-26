"""Action layer endpoints for orders, appointments, and complaints."""

from __future__ import annotations
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Request
from .. import models as m
from ..storage import Store

router = APIRouter(prefix="/api/v1", tags=["actions"])


def get_store(request: Request) -> Store:
    return request.app.state.store


@router.get("/orders/{order_id}/status", response_model=m.OrderStatus)
def get_order_status(order_id: str, store: Store = Depends(get_store)):
    ord_data = store.get_order(order_id.upper())
    if not ord_data:
        raise HTTPException(status_code=404, detail=f"Order {order_id} not found")
    return m.OrderStatus(**ord_data)


@router.post("/bookings", response_model=m.BookingOut)
def create_booking(booking: m.BookingCreate, store: Store = Depends(get_store)):
    res = store.create_booking(
        customer_id=booking.customer_id,
        service=booking.service,
        date=booking.date,
        time=booking.time,
    )
    return m.BookingOut(**res)


@router.post("/bookings/{booking_id}/cancel", response_model=m.BookingOut)
def cancel_booking(booking_id: str, store: Store = Depends(get_store)):
    res = store.cancel_booking(booking_id)
    if not res:
        raise HTTPException(status_code=404, detail="Booking not found")
    return m.BookingOut(**res)


@router.post("/complaints", response_model=m.ComplaintOut)
def create_complaint(complaint: m.ComplaintCreate, store: Store = Depends(get_store)):
    res = store.create_complaint(
        customer_id=complaint.customer_id,
        category=complaint.category,
        priority=complaint.priority,
        description=complaint.description,
        channel="web_or_api",
    )
    return m.ComplaintOut(**res)


@router.post("/complaints/{ticket_id}/escalate", response_model=m.ComplaintOut)
def escalate_complaint(ticket_id: str, store: Store = Depends(get_store)):
    res = store.escalate_complaint(ticket_id)
    if not res:
        raise HTTPException(status_code=404, detail="Complaint ticket not found")
    return m.ComplaintOut(**res)


@router.post("/complaints/{ticket_id}/resolve", response_model=m.ComplaintOut)
def resolve_complaint(ticket_id: str, payload: dict, store: Store = Depends(get_store)):
    notes = payload.get("resolution_notes", "Resolved by customer care operations.")
    res = store.resolve_complaint(ticket_id, notes)
    if not res:
        raise HTTPException(status_code=404, detail="Complaint ticket not found")
    return m.ComplaintOut(**res)


@router.get("/complaints", response_model=List[m.ComplaintOut])
def list_complaints(store: Store = Depends(get_store)):
    return [m.ComplaintOut(**c) for c in store.list_complaints()]
