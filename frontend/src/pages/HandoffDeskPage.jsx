import React, { useState, useEffect } from 'react';
import { wapiApi } from '../api';

export default function HandoffDeskPage() {
  const [complaints, setComplaints] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedTicket, setSelectedTicket] = useState(null);
  const [resolutionNotes, setResolutionNotes] = useState('');

  const loadData = async () => {
    setLoading(true);
    const data = await wapiApi.listComplaints();
    setComplaints(data);
    if (data.length > 0 && !selectedTicket) {
      setSelectedTicket(data[0]);
    }
    setLoading(false);
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleEscalate = async (ticketId) => {
    await wapiApi.escalateComplaint(ticketId);
    loadData();
  };

  const handleResolve = async (ticketId) => {
    if (!resolutionNotes.trim()) return;
    await wapiApi.resolveComplaint(ticketId, resolutionNotes);
    setResolutionNotes('');
    loadData();
  };

  return (
    <div style={{ display: 'grid', gridTemplateColumns: '380px 1fr', gap: '20px', height: 'calc(100vh - 120px)' }}>
      {/* Ticket List */}
      <div className="glass-panel" style={{ padding: '20px', display: 'flex', flexDirection: 'column', gap: '14px', overflowY: 'auto' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <h2 style={{ fontSize: '16px', fontWeight: 700, color: 'var(--text-main)' }}>
            Live Agent Inbox ({complaints.length})
          </h2>
          <button className="btn-secondary" style={{ padding: '4px 8px', fontSize: '11px' }} onClick={loadData}>
            ↻ Refresh
          </button>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
          {complaints.map((c) => {
            const isSelected = selectedTicket?.ticket_id === c.ticket_id;
            return (
              <div
                key={c.ticket_id}
                onClick={() => setSelectedTicket(c)}
                className="glass-card"
                style={{
                  padding: '14px',
                  cursor: 'pointer',
                  borderColor: isSelected ? 'var(--wa-green)' : 'var(--border-subtle)',
                  background: isSelected ? 'rgba(37, 211, 102, 0.05)' : 'rgba(255, 255, 255, 0.02)',
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
                  <span style={{ fontSize: '12px', fontWeight: 600, color: 'var(--text-main)' }}>
                    {c.ticket_id}
                  </span>
                  <span className={`badge ${c.status === 'resolved' ? 'badge-green' : c.priority === 'urgent' ? 'badge-rose' : 'badge-amber'}`}>
                    {c.status}
                  </span>
                </div>
                <div style={{ fontSize: '12px', color: 'var(--text-muted)', marginBottom: '6px', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                  {c.description}
                </div>
                <div style={{ fontSize: '11px', color: 'var(--text-dim)', display: 'flex', justifyContent: 'space-between' }}>
                  <span>Customer: {c.customer_id}</span>
                  <span>Priority: {c.priority}</span>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Ticket Detail & Resolution Panel */}
      <div className="glass-panel" style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: '20px' }}>
        {selectedTicket ? (
          <>
            <div style={{ borderBottom: '1px solid var(--border-subtle)', paddingBottom: '16px', display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '6px' }}>
                  <h2 style={{ fontSize: '18px', fontWeight: 700, color: 'var(--text-main)' }}>
                    Ticket {selectedTicket.ticket_id}
                  </h2>
                  <span className={`badge ${selectedTicket.priority === 'urgent' ? 'badge-rose' : 'badge-amber'}`}>
                    {selectedTicket.priority} priority
                  </span>
                </div>
                <div style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
                  Customer WhatsApp ID: +{selectedTicket.customer_id} • Category: {selectedTicket.category}
                </div>
              </div>

              <div style={{ display: 'flex', gap: '10px' }}>
                {selectedTicket.status !== 'resolved' && (
                  <button
                    className="btn-secondary"
                    style={{ color: '#fda4af', borderColor: 'rgba(251, 113, 133, 0.3)' }}
                    onClick={() => handleEscalate(selectedTicket.ticket_id)}
                  >
                    ⚡ Escalate to P1
                  </button>
                )}
              </div>
            </div>

            {/* Description & SLA */}
            <div className="glass-card" style={{ padding: '16px' }}>
              <span style={{ fontSize: '11px', color: 'var(--text-dim)', textTransform: 'uppercase', fontWeight: 600, display: 'block', marginBottom: '8px' }}>
                Customer Issue Statement
              </span>
              <p style={{ fontSize: '14px', color: 'var(--text-main)', lineHeight: 1.5 }}>
                "{selectedTicket.description}"
              </p>
              <div style={{ marginTop: '12px', paddingTop: '10px', borderTop: '1px solid var(--border-subtle)', fontSize: '11px', color: 'var(--accent-amber)' }}>
                ⏱ SLA Target: Response due by {selectedTicket.sla_timestamp?.slice(0, 19).replace('T', ' ')} UTC
              </div>
            </div>

            {/* Resolution Form */}
            {selectedTicket.status !== 'resolved' ? (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', marginTop: 'auto' }}>
                <span style={{ fontSize: '12px', fontWeight: 600, color: 'var(--text-main)' }}>
                  Agent Resolution Notes & Replacement Dispatch:
                </span>
                <textarea
                  rows="3"
                  placeholder="Enter resolution notes, courier replacement tracking, or customer settlement..."
                  value={resolutionNotes}
                  onChange={(e) => setResolutionNotes(e.target.value)}
                  style={{
                    width: '100%',
                    padding: '10px 14px',
                    background: 'rgba(255,255,255,0.03)',
                    border: '1px solid var(--border-subtle)',
                    borderRadius: '8px',
                    color: 'var(--text-main)',
                    fontSize: '13px',
                    outline: 'none',
                    resize: 'none',
                  }}
                />
                <button
                  className="btn-primary"
                  onClick={() => handleResolve(selectedTicket.ticket_id)}
                  disabled={!resolutionNotes.trim()}
                >
                  ✓ Mark Ticket Resolved & Notify Customer on WhatsApp
                </button>
              </div>
            ) : (
              <div className="glass-card" style={{ padding: '16px', background: 'rgba(37, 211, 102, 0.05)', borderColor: 'rgba(37, 211, 102, 0.3)' }}>
                <span style={{ fontSize: '12px', color: '#34d399', fontWeight: 600, display: 'block', marginBottom: '4px' }}>
                  ✓ Resolved by Support Operations
                </span>
                <p style={{ fontSize: '13px', color: 'var(--text-main)' }}>
                  Notes: {selectedTicket.resolution_notes}
                </p>
              </div>
            )}
          </>
        ) : (
          <div style={{ textAlign: 'center', margin: 'auto', color: 'var(--text-muted)' }}>
            Select a ticket from the inbox to inspect customer transcript and resolve.
          </div>
        )}
      </div>
    </div>
  );
}
