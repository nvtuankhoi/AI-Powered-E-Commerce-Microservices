import React from 'react'
import { useNavigate } from 'react-router-dom'
import { Bot, ChevronRight, User } from 'lucide-react'
import { ChatMessage as ChatMessageType } from '../../types'

interface Props {
  message: ChatMessageType
  onProductClick?: () => void
}

export const ChatMessageItem: React.FC<Props> = ({ message, onProductClick }) => {
  const isUser = message.role === 'user'
  const navigate = useNavigate()

  const handleProductClick = (productId: number) => {
    if (onProductClick) onProductClick()
    navigate(`/products/${productId}`)
  }

  return (
    <div className={`cw-msg-row ${isUser ? 'cw-msg-user' : ''}`}>
      {!isUser && (
        <div className="cw-msg-avatar">
          <Bot size={16} />
        </div>
      )}
      <div className="cw-msg-content">
        <div className={`cw-msg-bubble ${isUser ? 'cw-msg-bubble-user' : 'cw-msg-bubble-ai'}`}>
          {message.content.split('\n').map((line, i) => (
            <p key={i} style={{ margin: line ? '0 0 4px' : 0 }}>{line}</p>
          ))}
        </div>
        {!isUser && message.products && message.products.length > 0 && (
          <div className="cw-products-strip">
            {message.products.slice(0, 3).map((product) => (
              <button
                key={product.id}
                className="cw-prod-mini"
                onClick={() => handleProductClick(product.id)}
                type="button"
              >
                <div className="cw-prod-mini-img">
                  <img src={product.image_url} alt={product.name} />
                </div>
                <div className="cw-prod-mini-info">
                  <div className="cw-prod-mini-name">{product.name}</div>
                  <div className="cw-prod-mini-price">{Number(product.price).toLocaleString('vi-VN')}₫</div>
                </div>
                <ChevronRight size={14} className="cw-prod-mini-arrow" />
              </button>
            ))}
          </div>
        )}
      </div>
      {isUser && (
        <div className="cw-msg-avatar cw-msg-avatar-user">
          <User size={16} />
        </div>
      )}
    </div>
  )
}
