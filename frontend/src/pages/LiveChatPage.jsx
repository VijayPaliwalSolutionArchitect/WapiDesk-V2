import React, { useState, useEffect, useRef } from 'react';
import { wapiApi } from '../api';

export default function LiveChatPage() {
  const [sender, setSender] = useState('917000000001');
  const [input, setInput] = useState('');
  const [messages, setMessages] = useState([
    { role: 'assistant', text: 'Hello! Welcome to WapiDesk customer care. How can I help you today?', intent: 'greeting', timestamp: '10:00 AM' }
  ]);
  const [conversationId, setConversationId] = useState(null);
  const [windowActive, setWindowActive] = useState(true);
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSend = async (textToSend = null) => {
    const text = textToSend || input;
    if (!text.trim() || loading) return;

    const userMsg = { role: 'user', text, timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) };
    setMessages((prev) => [...prev, userMsg]);
    if (!textToSend) setInput('');
    setLoading(true);

    try {
      const res = await wapiApi.sendMessage(sender, text, conversationId);
      if (res.conversation_id) setConversationId(res.conversation_id);
      setWindowActive(res.window_active ?? true);

      const botMsg = {
        role: 'assistant',
        text: res.reply,
        intent: res.intent,
        confidence: res.confidence,
        sources: res.sources || [],
        actionTaken: res.action_taken,
        handedToHuman: res.handed_to_human,
        modelUsed: res.model_used,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      };
      setMessages((prev) => [...prev, botMsg]);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const samplePrompts = [
    "What is your standard delivery time in India?",
    "STATUS ORD-1001",
    "I want to book an appointment for dental checkup",
    "I want to speak to a human representative",
  ];

  return (
    <div style={{ display: 'grid', gridTemplateColumns: '320px 1fr', gap: '20px', height: 'calc(100vh - 120px)' }}>
      {/* Left Sidebar: Customer & Session Info */}
      <div className="glass-panel" style={{ padding: '20px', display: 'flex', flexDirection: 'column', gap: '16px' }}>
        <div>
          <h3 style={{ fontSize: '15px', fontWeight: 600, color: 'var(--text-main)', marginBottom: '8px' }}>
            WhatsApp Contact
          </h3>
          <input
            type="text"
            value={sender}
            onChange={(e) => setSender(e.target.value)}
            style={{
              width: '100%',
              padding: '8px 12px',
              background: 'rgba(0,0,0,0.3)',
              border: '1px solid var(--border-subtle)',
              borderRadius: '8px',
              color: 'var(--text-main)',
              fontSize: '13px',
            }}
          />
        </div>

        {/* 24-Hour Messaging Window Card */}
        <div className="glass-card" style={{ padding: '14px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
            <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>Meta 24-hr Window</span>
            <span className={`badge ${windowActive ? 'badge-green' : 'badge-amber'}`}>
              {windowActive ? '● Active' : '● Expired'}
            </span>
          </div>
          <p style={{ fontSize: '11px', color: 'var(--text-dim)', lineHeight: 1.4 }}>
            {windowActive
              ? 'Customer initiated interaction within 24 hours. Freeform conversational replies authorized by Meta.'
              : 'Window expired. Freeform messages blocked. Must dispatch approved Meta HSM template.'}
          </p>
        </div>

        {/* Quick Sample Prompts */}
        <div>
          <span style={{ fontSize: '12px', color: 'var(--text-muted)', display: 'block', marginBottom: '8px' }}>
            Quick Prompts:
          </span>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
            {samplePrompts.map((p, idx) => (
              <button
                key={idx}
                onClick={() => handleSend(p)}
                style={{
                  textAlign: 'left',
                  background: 'rgba(255,255,255,0.03)',
                  border: '1px solid var(--border-subtle)',
                  borderRadius: '6px',
                  padding: '8px 10px',
                  fontSize: '11px',
                  color: 'var(--text-muted)',
                  cursor: 'pointer',
                  transition: 'all 0.15s ease',
                }}
                onMouseOver={(e) => (e.currentTarget.style.color = 'var(--text-main)')}
                onMouseOut={(e) => (e.currentTarget.style.color = 'var(--text-muted)')}
              >
                "{p}"
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Right: Live WhatsApp Chat Window */}
      <div className="glass-panel" style={{ display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
        {/* Chat Header */}
        <div style={{ padding: '14px 20px', borderBottom: '1px solid var(--border-subtle)', display: 'flex', justifyContent: 'space-between', alignItems: 'center', background: 'rgba(0,0,0,0.2)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <div style={{ width: '36px', height: '36px', borderRadius: '50%', background: 'linear-gradient(135deg, #25D366, #128C7E)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 'bold', color: '#fff', fontSize: '16px' }}>
              W
            </div>
            <div>
              <div style={{ fontSize: '14px', fontWeight: 600, color: 'var(--text-main)' }}>+{sender}</div>
              <div style={{ fontSize: '11px', color: '#34d399' }}>● WhatsApp Cloud API Ingress</div>
            </div>
          </div>
          <div style={{ display: 'flex', gap: '8px' }}>
            <span className="badge badge-green">DPDP 2023 Masked</span>
            <span className="badge badge-blue">FastMCP Enabled</span>
          </div>
        </div>

        {/* Messages Stream */}
        <div style={{ flex: 1, overflowY: 'auto', padding: '20px', display: 'flex', flexDirection: 'column', gap: '14px' }}>
          {messages.map((m, idx) => {
            const isUser = m.role === 'user';
            return (
              <div
                key={idx}
                style={{
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: isUser ? 'flex-end' : 'flex-start',
                  maxWidth: '75%',
                  alignSelf: isUser ? 'flex-end' : 'flex-start',
                }}
              >
                <div
                  style={{
                    background: isUser ? '#075E54' : '#1e2433',
                    color: '#ffffff',
                    padding: '12px 16px',
                    borderRadius: isUser ? '14px 14px 2px 14px' : '14px 14px 14px 2px',
                    border: isUser ? 'none' : '1px solid var(--border-subtle)',
                    fontSize: '13px',
                    lineHeight: 1.5,
                  }}
                >
                  <div>{m.text}</div>
                  
                  {/* Citations block */}
                  {m.sources && m.sources.length > 0 && (
                    <div style={{ marginTop: '8px', paddingTop: '8px', borderTop: '1px solid rgba(255,255,255,0.1)' }}>
                      <span style={{ fontSize: '10px', color: 'var(--accent-blue)', fontWeight: 600 }}>
                        📎 CITATION: {m.sources[0].title}
                      </span>
                    </div>
                  )}

                  {/* Handoff pill */}
                  {m.handedToHuman && (
                    <div style={{ marginTop: '6px' }}>
                      <span className="badge badge-amber">👤 Live Agent Ticket Created</span>
                    </div>
                  )}
                </div>

                <div style={{ fontSize: '10px', color: 'var(--text-dim)', marginTop: '4px', display: 'flex', gap: '8px' }}>
                  <span>{m.timestamp}</span>
                  {m.intent && <span>• Intent: {m.intent}</span>}
                  {m.modelUsed && <span>• {m.modelUsed}</span>}
                </div>
              </div>
            );
          })}
          <div ref={messagesEndRef} />
        </div>

        {/* Input Composer */}
        <div style={{ padding: '14px 20px', borderTop: '1px solid var(--border-subtle)', background: 'rgba(0,0,0,0.2)', display: 'flex', gap: '12px' }}>
          <input
            type="text"
            placeholder="Type a WhatsApp message or customer query..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleSend()}
            style={{
              flex: 1,
              padding: '10px 14px',
              background: 'rgba(255,255,255,0.04)',
              border: '1px solid var(--border-subtle)',
              borderRadius: '8px',
              color: 'var(--text-main)',
              fontSize: '13px',
              outline: 'none',
            }}
          />
          <button className="btn-primary" onClick={() => handleSend()} disabled={loading}>
            {loading ? 'Sending...' : 'Send Message ➔'}
          </button>
        </div>
      </div>
    </div>
  );
}
