import React from 'react'

export const Footer: React.FC = () => (
  <footer style={{
    marginTop: '60px',
    background: '#111827',
    color: 'rgba(255,255,255,.6)',
    textAlign: 'center',
    padding: '24px',
    fontSize: '0.82rem'
  }}>
    <p>© 2024 Tech<span style={{ color: '#6366F1', fontWeight: 700 }}>Shop</span> — Hệ thống E-Commerce AI-Powered</p>
    <p style={{ marginTop: '4px', fontSize: '0.75rem', color: '#6366F1' }}>Powered by LSTM + GNN + RAG + Gemini</p>
  </footer>
)
