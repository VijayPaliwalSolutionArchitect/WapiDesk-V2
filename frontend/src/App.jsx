import React, { useState } from 'react';
import LiveChatPage from './pages/LiveChatPage';
import HandoffDeskPage from './pages/HandoffDeskPage';
import TemplatesPage from './pages/TemplatesPage';
import AdminSettingsPage from './pages/admin/AdminSettingsPage';

export default function App() {
  const [activeTab, setActiveTab] = useState('chat');

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column' }}>
      {/* Top Glass Navigation Bar */}
      <header
        style={{
          height: '64px',
          borderBottom: '1px solid var(--border-subtle)',
          background: 'rgba(10, 13, 20, 0.8)',
          backdropFilter: 'blur(16px)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          padding: '0 24px',
          position: 'sticky',
          top: 0,
          zIndex: 50,
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <div style={{ width: '28px', height: '28px', borderRadius: '8px', background: '#25D366', display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 'bold', color: '#0B0E14', fontSize: '15px' }}>
              W
            </div>
            <span style={{ fontSize: '16px', fontWeight: 700, color: 'var(--text-main)', letterSpacing: '-0.3px' }}>
              WapiDesk <span style={{ color: '#25D366', fontSize: '12px' }}>v2.0</span>
            </span>
          </div>

          <span className="badge badge-green">Meta WhatsApp Cloud API</span>

          {/* Nav Tabs */}
          <nav style={{ display: 'flex', gap: '4px', marginLeft: '16px' }}>
            <button
              onClick={() => setActiveTab('chat')}
              style={{
                background: activeTab === 'chat' ? 'rgba(37, 211, 102, 0.15)' : 'transparent',
                color: activeTab === 'chat' ? '#34d399' : 'var(--text-muted)',
                border: activeTab === 'chat' ? '1px solid rgba(37, 211, 102, 0.3)' : '1px solid transparent',
                borderRadius: '6px',
                padding: '6px 12px',
                fontSize: '12px',
                fontWeight: 600,
                cursor: 'pointer',
              }}
            >
              💬 Live WhatsApp Chat
            </button>
            <button
              onClick={() => setActiveTab('handoff')}
              style={{
                background: activeTab === 'handoff' ? 'rgba(37, 211, 102, 0.15)' : 'transparent',
                color: activeTab === 'handoff' ? '#34d399' : 'var(--text-muted)',
                border: activeTab === 'handoff' ? '1px solid rgba(37, 211, 102, 0.3)' : '1px solid transparent',
                borderRadius: '6px',
                padding: '6px 12px',
                fontSize: '12px',
                fontWeight: 600,
                cursor: 'pointer',
              }}
            >
              👤 Agent Handoff Desk
            </button>
            <button
              onClick={() => setActiveTab('templates')}
              style={{
                background: activeTab === 'templates' ? 'rgba(37, 211, 102, 0.15)' : 'transparent',
                color: activeTab === 'templates' ? '#34d399' : 'var(--text-muted)',
                border: activeTab === 'templates' ? '1px solid rgba(37, 211, 102, 0.3)' : '1px solid transparent',
                borderRadius: '6px',
                padding: '6px 12px',
                fontSize: '12px',
                fontWeight: 600,
                cursor: 'pointer',
              }}
            >
              📑 HSM Templates (24h Window)
            </button>
            <button
              onClick={() => setActiveTab('admin')}
              style={{
                background: activeTab === 'admin' ? 'rgba(37, 211, 102, 0.15)' : 'transparent',
                color: activeTab === 'admin' ? '#34d399' : 'var(--text-muted)',
                border: activeTab === 'admin' ? '1px solid rgba(37, 211, 102, 0.3)' : '1px solid transparent',
                borderRadius: '6px',
                padding: '6px 12px',
                fontSize: '12px',
                fontWeight: 600,
                cursor: 'pointer',
              }}
            >
              ⚙️ Admin & Budget Router
            </button>
          </nav>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <span style={{ fontSize: '12px', color: 'var(--text-dim)' }}>Port :5176 ⇄ :8094</span>
          <span className="badge badge-blue">CI 100% 🟢</span>
        </div>
      </header>

      {/* Main Content Area */}
      <main style={{ flex: 1, padding: '20px 24px' }}>
        {activeTab === 'chat' && <LiveChatPage />}
        {activeTab === 'handoff' && <HandoffDeskPage />}
        {activeTab === 'templates' && <TemplatesPage />}
        {activeTab === 'admin' && <AdminSettingsPage />}
      </main>
    </div>
  );
}
