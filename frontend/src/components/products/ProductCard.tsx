import React, { useState, useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Bot, Heart, Monitor, ShoppingCart, Target } from 'lucide-react'
import { Product, Recommendation } from '../../types'
import { useAuthStore } from '../../store/authStore'
import { productApi } from '../../api/productApi'
import './ProductCard.css'

interface ProductCardProps {
  product:
    | Product
    | Recommendation
    | {
        product_id?: number
        id?: number
        name: string
        price: string | number
        image_url: string
        category?: string | { name: string }
        rating?: number
        score?: number
        reason?: string
        is_wishlisted?: boolean
      }
  onAddToCart?: (productId: number) => void
}

export const ProductCard: React.FC<ProductCardProps> = ({ product, onAddToCart }) => {
  const navigate = useNavigate()
  const { isLoggedIn } = useAuthStore()
  
  // Resolve ID: prefer explicit `id`, fall back to `product_id`
  // Both recommend/trending APIs use `product_id` which is the same as the DB product `id`
  const idFromId = 'id' in product && typeof product.id === 'number' ? product.id : 0
  const idFromProductId = 'product_id' in product && typeof (product as any).product_id === 'number' ? (product as any).product_id : 0
  const id = idFromId || idFromProductId

  const [isWishlisted, setIsWishlisted] = useState<boolean>(
    'is_wishlisted' in product ? !!(product as any).is_wishlisted : false
  )

  useEffect(() => {
    setIsWishlisted('is_wishlisted' in product ? !!(product as any).is_wishlisted : false)
  }, [product])

  const handleWishlistToggle = async (e: React.MouseEvent) => {
    e.preventDefault()
    e.stopPropagation()
    if (!isLoggedIn) {
      navigate('/login')
      return
    }
    try {
      const res = await productApi.toggleWishlist(id)
      setIsWishlisted(res.data.is_wishlisted)
    } catch (err) {
      console.error('Error toggling wishlist', err)
    }
  }

  const categoryName =
    typeof product.category === 'object' && product.category
      ? (product.category as { name: string }).name
      : ((product.category as string | undefined) ?? 'Tech')
  const price = Number(product.price)
  const originalPrice = price * 1.15

  const score = 'score' in product && typeof product.score === 'number' ? product.score : null;
  const aiReason = 'reason' in product && typeof product.reason === 'string' ? product.reason : null;

  return (
    <div className="product-card">
      {score !== null && (
        <div className={`ai-score-badge ${score >= 0.85 ? 'score-90' : score >= 0.75 ? 'score-80' : 'score-70'}`}>
          <Bot size={12} /> {score.toFixed(2)}
        </div>
      )}
      <button className={`wishlist-btn ${isWishlisted ? 'active' : ''}`} onClick={handleWishlistToggle} title="Yêu thích">
        <Heart size={16} fill={isWishlisted ? '#EF4444' : 'none'} color={isWishlisted ? '#EF4444' : 'currentColor'} />
      </button>
      <Link to={`/products/${id}`} style={{ textDecoration: 'none' }}>
        <div className="product-img">
          {product.image_url ? (
            <img src={product.image_url} alt={product.name} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
          ) : (
            <div className="product-img-inner">
              <div className="product-img-glow" style={{ background: '#818CF8' }}></div>
              <Monitor size={48} color="#6366F1" />
            </div>
          )}
        </div>
      </Link>
      <div className="product-info">
        <div className="product-brand">{categoryName}</div>
        <Link to={`/products/${id}`} style={{ textDecoration: 'none' }}>
          <div className="product-name">{product.name}</div>
        </Link>
        
        <div className="stars">
          <span className="star full">★</span>
          <span className="star full">★</span>
          <span className="star full">★</span>
          <span className="star full">★</span>
          <span className="star half">★</span>
          <span className="rating-text">
            {'rating' in product && product.rating ? product.rating.toFixed(1) : '4.8'}
            {' '}
            {'review_count' in product && typeof (product as any).review_count === 'number'
              ? `(${(product as any).review_count.toLocaleString('vi-VN')} đánh giá)`
              : ''}
          </span>
        </div>

        {score !== null && (
          <div className="score-meter">
            <div className="score-meter-label">
              <span>Độ phù hợp AI</span>
              <span style={{ fontWeight: 700, color: 'var(--green)' }}>{Math.round(score * 100)}%</span>
            </div>
            <div className="score-meter-bar">
              <div className="score-meter-fill fill-green" style={{ width: `${Math.round(score * 100)}%` }}></div>
            </div>
          </div>
        )}

        {aiReason && (
          <div className="ai-reason">
            <Target size={13} className="ai-reason-icon" />
            {aiReason}
          </div>
        )}

        <div className="product-pricing">
          <span className="price-current">{price.toLocaleString('vi-VN')}₫</span>
          {'original_price' in product && (product as any).original_price ? (
            <>
              <span className="price-original">{Number((product as any).original_price).toLocaleString('vi-VN')}₫</span>
              <span className="discount-tag">
                -{Math.round((1 - price / Number((product as any).original_price)) * 100)}%
              </span>
            </>
          ) : null}
        </div>
        
        {onAddToCart && (
          <button
            className="add-cart-btn"
            onClick={(e) => {
              e.preventDefault();
              onAddToCart(id);
            }}
          >
            <ShoppingCart size={15} /> Thêm giỏ hàng
          </button>
        )}
      </div>
    </div>
  )
}
