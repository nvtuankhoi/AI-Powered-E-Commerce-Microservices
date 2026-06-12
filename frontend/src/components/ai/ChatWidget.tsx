import React, { useEffect, useMemo, useRef, useState } from 'react'
import { isAxiosError } from 'axios'
import { Bot, MessageCircle, Minus, Send, Trash2, X } from 'lucide-react'
import { aiApi } from '../../api/aiApi'
import { useAuthStore } from '../../store/authStore'
import { ChatMessage } from '../../types'
import { ChatMessageItem } from './ChatMessage'
import './ChatWidget.css'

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
  content: 'Xin chào! Tôi là trợ lý mua sắm AI của TechShop. Bạn đang tìm sản phẩm nào hôm nay?',
}

export const ChatWidget: React.FC = () => {
  const { user, isLoggedIn } = useAuthStore()
  const [isOpen, setIsOpen] = useState(false)
  const [messages, setMessages] = useState<ChatMessage[]>([welcomeMessage])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const bottomRef = useRef<HTMLDivElement | null>(null)
  const sessionId = useMemo(() => getChatSessionId(), [])

  useEffect(() => {
    if (isOpen) {
      bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
    }
  }, [messages, loading, isOpen])

  const handleSend = async () => {
    const trimmed = input.trim()
    if (!trimmed || loading) return

    const userMsg: ChatMessage = { role: 'user', content: trimmed }
    const nextHistory = [...messages, userMsg]
    setMessages(nextHistory)
    setInput('')
    setLoading(true)

    try {
      const response = await aiApi.chat({
        query: trimmed,
        user_id: user?.id ?? 0,
        session_id: sessionId,
        chat_history: nextHistory,
      })
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: response.data.response,
          products: response.data.products,
        },
      ])
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: getErrorMessage(error, 'Xin lỗi, có lỗi xảy ra. Vui lòng thử lại.'),
        },
      ])
    } finally {
      setLoading(false)
    }
  }

  const handleClear = () => {
    setMessages([welcomeMessage])
  }

  const handleQuickReply = (text: string) => {
    setInput(text)
  }

  return (
    <>
      {/* Floating Action Button */}
      <button
        className={`chat-fab ${isOpen ? 'open' : ''}`}
        onClick={() => setIsOpen(!isOpen)}
        title={isOpen ? 'Đóng chat' : 'Chat với AI'}
      >
        {isOpen ? <X size={22} /> : <MessageCircle size={22} />}
      </button>

      {/* Chat Panel */}
      {isOpen && (
        <div className="chat-widget">
          {/* Header */}
          <div className="cw-header">
            <div className="cw-header-avatar">
              <Bot size={18} />
            </div>
            <div className="cw-header-info">
              <div className="cw-header-name">AI Shopping Assistant</div>
              <div className="cw-header-status">Online • RAG + FAISS</div>
            </div>
            <div className="cw-header-actions">
              <button onClick={handleClear} title="Xoá lịch sử">
                <Trash2 size={15} />
              </button>
              <button onClick={() => setIsOpen(false)} title="Thu nhỏ">
                <Minus size={15} />
              </button>
            </div>
          </div>

          {/* Messages */}
          <div className="cw-messages">
            {messages.map((msg, i) => (
              <ChatMessageItem
                key={`${msg.role}-${i}-${msg.content.slice(0, 12)}`}
                message={msg}
                onProductClick={() => setIsOpen(false)}
              />
            ))}
            {loading && (
              <div className="cw-typing">
                <div className="cw-msg-avatar">
                  <Bot size={14} />
                </div>
                <div className="cw-typing-dots">
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
              </div>
            )}
            <div ref={bottomRef} />
          </div>

          {/* Quick Replies */}
          <div className="cw-quick-replies">
            <button className="cw-qr-btn" onClick={() => handleQuickReply('Laptop gaming dưới 25 triệu')}>
              Laptop gaming dưới 25tr
            </button>
            <button className="cw-qr-btn" onClick={() => handleQuickReply('Tai nghe chống ồn')}>
              Tai nghe chống ồn
            </button>
            <button className="cw-qr-btn" onClick={() => handleQuickReply('Điện thoại chụp ảnh đẹp')}>
              ĐT chụp ảnh đẹp
            </button>
          </div>

          {/* Input */}
          <div className="cw-input-bar">
            <textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault()
                  void handleSend()
                }
              }}
              placeholder={isLoggedIn ? 'Hỏi AI về sản phẩm...' : 'Đăng nhập để chat với AI...'}
              rows={1}
            />
            <button
              className="cw-send-btn"
              onClick={() => void handleSend()}
              disabled={loading || !input.trim()}
            >
              <Send size={16} />
            </button>
          </div>
        </div>
      )}
    </>
  )
}
