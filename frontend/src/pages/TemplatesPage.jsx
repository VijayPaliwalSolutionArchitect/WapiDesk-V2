import React, { useState, useEffect } from 'react';
import { wapiApi } from '../api';

export default function TemplatesPage() {
  const [templates, setTemplates] = useState([]);
  const [targetCustomer, setTargetCustomer] = useState('917000000001');
  const [selectedTemplate, setSelectedTemplate] = useState('shipping_update_v1');
  const [p1, setP1] = useState('Vijay');
  const [p2, setP2] = useState('ORD-1001');
  const [p3, setP3] = useState('https://track.bluedart.example');
  const [statusMsg, setStatusMsg] = useState(null);

  useEffect(() => {
    wapiApi.listTemplates().then(setTemplates);
  }, []);

  const handleSendTemplate = async () => {
    try {
      const res = await wapiApi.sendTemplate(targetCustomer, selectedTemplate, {
        "1": p1,
        "2": p2,
        "3": p3,
      });
      setStatusMsg({
        type: 'success',
        text: `✓ HSM Template '${selectedTemplate}' dispatched to +${targetCustomer}. Meta Message ID: ${res.message_id}. 24-Hour Customer Session Window Re-Opened!`,
      });
    } catch (err) {
      setStatusMsg({
        type: 'error',
        text: `Failed to dispatch template: ${err.message}`,
      });
    }
  };

  return (
    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px' }}>
      {/* Template Catalog */}
      <div className="glass-panel" style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: '16px' }}>
        <h2 style={{ fontSize: '16px', fontWeight: 700, color: 'var(--text-main)' }}>
          Meta Pre-Approved HSM Templates
        </h2>
        <p style={{ fontSize: '12px', color: 'var(--text-muted)', lineHeight: 1.5 }}>
          According to Meta WhatsApp Business policies, outbound messaging past the 24-hour session window requires pre-approved HSM templates. Sending a template re-activates conversational messaging.
        </p>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', marginTop: '10px' }}>
          {templates.map((t) => (
            <div
              key={t.name}
              onClick={() => setSelectedTemplate(t.name)}
              className="glass-card"
              style={{
                padding: '14px',
                cursor: 'pointer',
                borderColor: selectedTemplate === t.name ? 'var(--wa-green)' : 'var(--border-subtle)',
                background: selectedTemplate === t.name ? 'rgba(37, 211, 102, 0.05)' : 'rgba(255, 255, 255, 0.02)',
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
                <span style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-main)' }}>{t.name}</span>
                <span className="badge badge-green">APPROVED</span>
              </div>
              <div style={{ fontSize: '11px', color: 'var(--text-dim)' }}>
                Category: {t.category} • Language: {t.language}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Dispatch Console */}
      <div className="glass-panel" style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: '16px' }}>
        <h2 style={{ fontSize: '16px', fontWeight: 700, color: 'var(--text-main)' }}>
          Dispatch Template & Re-Open 24h Window
        </h2>

        <div>
          <label style={{ fontSize: '12px', color: 'var(--text-muted)', display: 'block', marginBottom: '6px' }}>
            Recipient WhatsApp Number
          </label>
          <input
            type="text"
            value={targetCustomer}
            onChange={(e) => setTargetCustomer(e.target.value)}
            style={{ width: '100%', padding: '8px 12px', background: 'rgba(0,0,0,0.3)', border: '1px solid var(--border-subtle)', borderRadius: '8px', color: 'var(--text-main)', fontSize: '13px' }}
          />
        </div>

        <div>
          <label style={{ fontSize: '12px', color: 'var(--text-muted)', display: 'block', marginBottom: '6px' }}>
            Parameter {"{{1}}"} (Customer Name)
          </label>
          <input
            type="text"
            value={p1}
            onChange={(e) => setP1(e.target.value)}
            style={{ width: '100%', padding: '8px 12px', background: 'rgba(0,0,0,0.3)', border: '1px solid var(--border-subtle)', borderRadius: '8px', color: 'var(--text-main)', fontSize: '13px' }}
          />
        </div>

        <div>
          <label style={{ fontSize: '12px', color: 'var(--text-muted)', display: 'block', marginBottom: '6px' }}>
            Parameter {"{{2}}"} (Order ID / Date)
          </label>
          <input
            type="text"
            value={p2}
            onChange={(e) => setP2(e.target.value)}
            style={{ width: '100%', padding: '8px 12px', background: 'rgba(0,0,0,0.3)', border: '1px solid var(--border-subtle)', borderRadius: '8px', color: 'var(--text-main)', fontSize: '13px' }}
          />
        </div>

        <div>
          <label style={{ fontSize: '12px', color: 'var(--text-muted)', display: 'block', marginBottom: '6px' }}>
            Parameter {"{{3}}"} (Tracking Link / Service)
          </label>
          <input
            type="text"
            value={p3}
            onChange={(e) => setP3(e.target.value)}
            style={{ width: '100%', padding: '8px 12px', background: 'rgba(0,0,0,0.3)', border: '1px solid var(--border-subtle)', borderRadius: '8px', color: 'var(--text-main)', fontSize: '13px' }}
          />
        </div>

        <button className="btn-primary" style={{ marginTop: '10px' }} onClick={handleSendTemplate}>
          ⚡ Dispatch Template to WhatsApp
        </button>

        {statusMsg && (
          <div
            className="glass-card"
            style={{
              padding: '12px',
              fontSize: '12px',
              borderColor: statusMsg.type === 'success' ? 'var(--wa-green)' : 'var(--accent-rose)',
              color: statusMsg.type === 'success' ? '#34d399' : '#fda4af',
            }}
          >
            {statusMsg.text}
          </div>
        )}
      </div>
    </div>
  );
}
