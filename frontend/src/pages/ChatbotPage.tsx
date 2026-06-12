import React, { useEffect, useMemo, useRef, useState } from 'react'
import { isAxiosError } from 'axios'
import { Link } from 'react-router-dom'
import { aiApi } from '../api/aiApi'
import { ChatMessageItem } from '../components/ai/ChatMessage'
import { Toast } from '../components/ui/Toast'
import { useAuthStore } from '../store/authStore'
import { ChatMessage } from '../types'
import './ChatbotPage.css'

const getChatSessionId = () => {
  const key = 'shopai-chat-session-id'
  const existing = sessionStorage.getItem(key)
  if (existing) return existing

  const generated = typeof crypto !== 'undefined' && 'randomUUID' in crypto ? crypto.randomUUID() : `${Date.now()}`
  sessionStorage.setItem(key, generated)
  return generated
}

const getErrorMessage = (error: unknown, fallback: string) => {
  if (isAxiosError(error)) {
    const data = error.response?.data
    if (data && typeof data === 'object') {
      if ('message' in data && typeof data.message === 'string') return data.message
      if ('detail' in data && typeof data.detail === 'string') return data.detail
    }
  }
  return fallback
}

const welcomeMessage: ChatMessage = {
  role: 'assistant',
  content: 'Xin chào! Tôi là trợ lý mua sắm AI của ShopAI. Bạn đang tìm sản phẩm nào hôm nay?',
}

const TypingIndicator: React.FC = () => (
  <div className="msg-row">
    <div className="msg-avatar">🤖</div>
    <div>
      <div className="msg-bubble msg-thinking">
        <span className="dot"></span>
        <span className="dot"></span>
        <span className="dot"></span>
      </div>
    </div>
  </div>
)

export const ChatbotPage: React.FC = () => {
  const { user } = useAuthStore()
  const [messages, setMessages] = useState<ChatMessage[]>([welcomeMessage])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [toast, setToast] = useState<{ message: string; type: 'success' | 'error' } | null>(null)
  const bottomRef = useRef<HTMLDivElement | null>(null)
  const sessionId = useMemo(() => getChatSessionId(), [])

  useEffect(() => {
    // Add the chatbot theme class to the body when this component mounts
    document.body.classList.add('chatbot-theme')
    return () => {
      document.body.classList.remove('chatbot-theme')
    }
  }, [])

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  const handleSendMessage = async () => {
    const trimmedInput = input.trim()
    if (!trimmedInput || loading) return

    const userMessage: ChatMessage = { role: 'user', content: trimmedInput }
    const nextHistory = [...messages, userMessage]
    setMessages(nextHistory)
    setInput('')
    setLoading(true)

    try {
      const response = await aiApi.chat({
        query: trimmedInput,
        user_id: user?.id ?? 0,
        session_id: sessionId,
        chat_history: nextHistory,
      })
      setMessages((current) => [
        ...current,
        {
          role: 'assistant',
          content: response.data.response,
          products: response.data.products,
        },
      ])
    } catch (error) {
      setToast({ message: getErrorMessage(error, 'Không thể gửi tin nhắn tới AI. Vui lòng thử lại.'), type: 'error' })
      setMessages((current) => current.slice(0, -1))
    } finally {
      setLoading(false)
    }
  }

  const handleClearHistory = () => {
    setMessages([welcomeMessage])
    setToast({ message: 'Đã xoá lịch sử trò chuyện.', type: 'success' })
  }

  // Lấy các sản phẩm từ tin nhắn cuối cùng của assistant để hiển thị ở product-panel
  const lastAssistantMessage = [...messages].reverse().find(m => m.role === 'assistant');
  const recommendedProducts = lastAssistantMessage?.products || [];

  // Lấy câu hỏi cuối cùng của user để hiển thị trong faiss-info banner
  const lastUserQuery = useMemo(() => {
    return [...messages].reverse().find((m) => m.role === 'user')?.content || null
  }, [messages])

  return (
    <div className="chatbot-main">
      {/* ═══════════ LEFT: CHAT PANEL ═══════════ */}
      <div className="chat-panel">
        <div className="chat-header">
          <div className="chat-avatar">🤖</div>
          <div className="chat-header-info">
            <div className="chat-header-name">AI Shopping Assistant</div>
            <div className="chat-header-sub">RAG + Vector Search đang hoạt động</div>
          </div>
          <div className="chat-tools">
            <button className="icon-btn" onClick={handleClearHistory} title="Xoá lịch sử">🗑️</button>
          </div>
        </div>

        <div className="chat-messages">
          {messages.map((message, index) => (
            <ChatMessageItem key={`${message.role}-${index}-${message.content.slice(0, 12)}`} message={message} />
          ))}
          {loading && <TypingIndicator />}
          <div ref={bottomRef} />
        </div>

        <div className="quick-replies">
          <button className="qr-btn" onClick={() => setInput('Laptop gaming dưới 25 triệu')}>💻 Laptop gaming dưới 25tr</button>
          <button className="qr-btn" onClick={() => setInput('Tai nghe chống ồn giá rẻ')}>🎧 Tai nghe chống ồn</button>
          <button className="qr-btn" onClick={() => setInput('Điện thoại chụp ảnh đẹp')}>📱 Điện thoại chụp ảnh đẹp</button>
        </div>

        <div className="input-bar">
          <div className="input-wrap">
            <textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault()
                  void handleSendMessage()
                }
              }}
              placeholder="Nhập yêu cầu tìm kiếm hoặc hỏi đáp..."
            />
          </div>
          <button className="send-btn" onClick={() => void handleSendMessage()} disabled={loading || !input.trim()}>
            ➤
          </button>
        </div>
      </div>

      {/* RE-SIZE DIVIDER */}
      <div className="divider"></div>

      {/* ═══════════ RIGHT: PRODUCT PANEL ═══════════ */}
      <div className="product-panel">
        <div className="product-panel-header">
          <div className="product-panel-title">
            📦 Gợi ý nổi bật
            <span className="faiss-badge">FAISS Vector Search</span>
          </div>
          <div className="panel-sub">
            {recommendedProducts.length} kết quả <span className="panel-sub-dot">•</span> Cập nhật tức thời
          </div>
        </div>

        {lastUserQuery && (
          <div className="faiss-info">
            <div className="faiss-icon">⚡</div>
            <div className="faiss-query">
              <div className="faiss-query-label">Truy vấn được phân tích (FAISS index):</div>
              <div className="faiss-query-text">"{lastUserQuery}"</div>
            </div>
            <span className="faiss-badge-http">
              GET /api/chatbot/message
            </span>
          </div>
        )}

        {recommendedProducts.length > 0 ? (
          <div className="carousel-wrapper">
            <div className="carousel-label">Dựa trên yêu cầu gần nhất của bạn</div>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))', gap: '16px' }}>
              {recommendedProducts.map((product, idx) => (
                <Link key={product.id} to={`/products/${product.id}`} className="p-card">
                  <div className="rank-badge rank-1" style={{ position: 'absolute', top: 10, left: 10, zIndex: 10 }}>#{idx + 1}</div>
                  <div className="p-card-img" style={{ background: '#fff' }}>
                    <img src={product.image_url} alt={product.name} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                  </div>
                  <div className="p-card-body">
                    <div className="p-card-brand">{product.category || 'TECH'}</div>
                    <div className="p-card-name">{product.name}</div>
                    <div className="p-card-price">
                      <span className="price-main">{Number(product.price).toLocaleString('vi-VN')}₫</span>
                    </div>
                    <div className="p-card-actions">
                      <button className="detail-btn">Xem chi tiết</button>
                    </div>
                  </div>
                </Link>
              ))}
            </div>
          </div>
        ) : (
          <div className="carousel-wrapper" style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--text-3)' }}>
            Hãy trò chuyện với AI để nhận gợi ý sản phẩm
          </div>
        )}
      </div>

      {toast && <Toast message={toast.message} type={toast.type} onClose={() => setToast(null)} />}
    </div>
  )
}
