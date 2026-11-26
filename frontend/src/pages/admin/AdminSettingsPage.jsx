import React, { useState, useEffect } from 'react';
import { wapiApi } from '../../api';

export default function AdminSettingsPage() {
  const [stats, setStats] = useState(null);
  const [models, setModels] = useState(null);

  useEffect(() => {
    wapiApi.getAdminStats().then(setStats);
    wapiApi.getModelOverview().then(setModels);
  }, []);

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
      {/* KPI Cards */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '16px' }}>
        <div className="glass-panel" style={{ padding: '16px' }}>
          <span style={{ fontSize: '11px', color: 'var(--text-dim)', textTransform: 'uppercase', fontWeight: 600 }}>
            Total Conversations
          </span>
          <div style={{ fontSize: '24px', fontWeight: 700, color: 'var(--text-main)', marginTop: '4px' }}>
            {stats ? stats.total_conversations : '--'}
          </div>
          <span style={{ fontSize: '11px', color: '#34d399' }}>● 100% WhatsApp Connected</span>
        </div>

        <div className="glass-panel" style={{ padding: '16px' }}>
          <span style={{ fontSize: '11px', color: 'var(--text-dim)', textTransform: 'uppercase', fontWeight: 600 }}>
            CSAT Satisfaction
          </span>
          <div style={{ fontSize: '24px', fontWeight: 700, color: 'var(--text-main)', marginTop: '4px' }}>
            {stats ? stats.csat_average : '--'} / 5.0
          </div>
          <span style={{ fontSize: '11px', color: 'var(--text-muted)' }}>{stats ? stats.csat_count : 0} reviews</span>
        </div>

        <div className="glass-panel" style={{ padding: '16px' }}>
          <span style={{ fontSize: '11px', color: 'var(--text-dim)', textTransform: 'uppercase', fontWeight: 600 }}>
            Open Complaints
          </span>
          <div style={{ fontSize: '24px', fontWeight: 700, color: stats?.open_complaints > 0 ? 'var(--accent-amber)' : 'var(--text-main)', marginTop: '4px' }}>
            {stats ? stats.open_complaints : '--'}
          </div>
          <span style={{ fontSize: '11px', color: 'var(--text-muted)' }}>SLA tracked</span>
        </div>

        <div className="glass-panel" style={{ padding: '16px' }}>
          <span style={{ fontSize: '11px', color: 'var(--text-dim)', textTransform: 'uppercase', fontWeight: 600 }}>
            AI Model Spend (Total)
          </span>
          <div style={{ fontSize: '24px', fontWeight: 700, color: 'var(--text-main)', marginTop: '4px' }}>
            ${stats ? stats.total_ai_spend_usd : '0.00'}
          </div>
          <span style={{ fontSize: '11px', color: '#34d399' }}>5-Pool Dynamic Router</span>
        </div>
      </div>

      {/* 5-Pool Dynamic Model Router Ledger */}
      <div className="glass-panel" style={{ padding: '24px' }}>
        <h3 style={{ fontSize: '16px', fontWeight: 700, color: 'var(--text-main)', marginBottom: '16px' }}>
          5-Pool Model Budget Router & Ledger
        </h3>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: '14px' }}>
          <div className="glass-card" style={{ padding: '14px' }}>
            <span className="badge badge-green" style={{ marginBottom: '8px' }}>Ultra-Fast</span>
            <div style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-main)' }}>Groq Llama 3.3 70B</div>
            <div style={{ fontSize: '11px', color: 'var(--text-dim)', marginTop: '4px' }}>Intent & Fast Ingress</div>
            <div style={{ fontSize: '11px', color: 'var(--accent-blue)', marginTop: '8px' }}>$0.00059 / 1k tokens</div>
          </div>

          <div className="glass-card" style={{ padding: '14px' }}>
            <span className="badge badge-blue" style={{ marginBottom: '8px' }}>Balanced</span>
            <div style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-main)' }}>OpenAI GPT-4o Mini</div>
            <div style={{ fontSize: '11px', color: 'var(--text-dim)', marginTop: '4px' }}>Multi-Turn Support</div>
            <div style={{ fontSize: '11px', color: 'var(--accent-blue)', marginTop: '8px' }}>$0.00015 / 1k tokens</div>
          </div>

          <div className="glass-card" style={{ padding: '14px' }}>
            <span className="badge badge-amber" style={{ marginBottom: '8px' }}>High-Reasoning</span>
            <div style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-main)' }}>Claude 3.5 Sonnet</div>
            <div style={{ fontSize: '11px', color: 'var(--text-dim)', marginTop: '4px' }}>Complex Disputes</div>
            <div style={{ fontSize: '11px', color: 'var(--accent-blue)', marginTop: '8px' }}>$0.00300 / 1k tokens</div>
          </div>

          <div className="glass-card" style={{ padding: '14px' }}>
            <span className="badge badge-green" style={{ marginBottom: '8px' }}>Economy</span>
            <div style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-main)' }}>Gemini 2.0 Flash</div>
            <div style={{ fontSize: '11px', color: 'var(--text-dim)', marginTop: '4px' }}>Broadcast Copy</div>
            <div style={{ fontSize: '11px', color: 'var(--accent-blue)', marginTop: '8px' }}>$0.00010 / 1k tokens</div>
          </div>

          <div className="glass-card" style={{ padding: '14px' }}>
            <span className="badge badge-rose" style={{ marginBottom: '8px' }}>Offline / Air-Gap</span>
            <div style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-main)' }}>Local Qwen 2.5 14B</div>
            <div style={{ fontSize: '11px', color: 'var(--text-dim)', marginTop: '4px' }}>Hard-Cap Failover</div>
            <div style={{ fontSize: '11px', color: '#34d399', marginTop: '8px' }}>$0.00 (Zero Egress)</div>
          </div>
        </div>
      </div>
    </div>
  );
}
