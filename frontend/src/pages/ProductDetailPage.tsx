import React, { useEffect, useMemo, useState } from 'react'
import { isAxiosError } from 'axios'
import { Bot, Heart, ShoppingCart } from 'lucide-react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { aiApi } from '../api/aiApi'
import { cartApi } from '../api/cartApi'
import { productApi } from '../api/productApi'
import { Button } from '../components/ui/Button'
import { Spinner } from '../components/ui/Spinner'
import { Toast } from '../components/ui/Toast'
import { useAuthStore } from '../store/authStore'
import { useCartStore } from '../store/cartStore'
import { Product, Recommendation } from '../types'
import './ProductDetailPage.css'

const getSessionId = () => {
  const key = 'shopai-session-id'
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

type DetailItem = { label: string; value: string | number | boolean }
const detailValueToText = (value: string | number | boolean) => {
  if (typeof value === 'boolean') return value ? 'Có' : 'Không'
  return String(value)
}

const getProductDetails = (product: Product): DetailItem[] => {
  if (product.book) {
    return [
      { label: 'Tác giả', value: product.book.author },
      { label: 'Nhà xuất bản', value: product.book.publisher },
      { label: 'ISBN', value: product.book.isbn },
      { label: 'Số trang', value: product.book.pages },
      { label: 'Ngôn ngữ', value: product.book.language },
      { label: 'Thể loại', value: product.book.genre },
    ]
  }

  if (product.electronics) {
    return [
      { label: 'Thương hiệu', value: product.electronics.brand },
      { label: 'Model', value: product.electronics.model_number },
      { label: 'Bảo hành', value: `${product.electronics.warranty_months} tháng` },
      { label: 'Màu sắc', value: product.electronics.color_options.join(', ') || 'Đang cập nhật' },
      ...Object.entries(product.electronics.specs).map(([key, value]) => ({ label: key, value })),
    ]
  }

  if (product.fashion) {
    return [
      { label: 'Thương hiệu', value: product.fashion.brand },
      { label: 'Chất liệu', value: product.fashion.material },
      { label: 'Giới tính', value: product.fashion.gender },
      { label: 'Mùa', value: product.fashion.season },
      { label: 'Kích thước', value: product.fashion.sizes.join(', ') },
      { label: 'Màu sắc', value: product.fashion.colors.join(', ') },
    ]
  }

  if (product.food) {
    return [
      { label: 'Khối lượng', value: `${product.food.weight_g} g` },
      { label: 'Hạn sử dụng', value: `${product.food.expiry_days} ngày` },
      { label: 'Thành phần', value: product.food.ingredients },
      { label: 'Hữu cơ', value: product.food.is_organic },
      { label: 'Xuất xứ', value: product.food.origin },
    ]
  }

  if (product.sports) {
    return [
      { label: 'Thương hiệu', value: product.sports.brand },
      { label: 'Bộ môn', value: product.sports.sport_type },
      { label: 'Chất liệu', value: product.sports.material },
      { label: 'Độ tuổi phù hợp', value: product.sports.suitable_age },
    ]
  }

  if (product.toys) {
    return [
      { label: 'Thương hiệu', value: product.toys.brand },
      { label: 'Độ tuổi', value: `${product.toys.age_min} - ${product.toys.age_max} tuổi` },
      { label: 'Chất liệu', value: product.toys.material },
      { label: 'Số chi tiết', value: product.toys.num_pieces },
    ]
  }

  if (product.home_appliance) {
    return [
      { label: 'Thương hiệu', value: product.home_appliance.brand },
      { label: 'Công suất', value: `${product.home_appliance.power_watt}W` },
      { label: 'Bảo hành', value: `${product.home_appliance.warranty_months} tháng` },
      { label: 'Nhãn năng lượng', value: product.home_appliance.energy_rating },
    ]
  }

  if (product.beauty) {
    return [
      { label: 'Thương hiệu', value: product.beauty.brand },
      { label: 'Loại da', value: product.beauty.skin_type },
      { label: 'Dung tích', value: `${product.beauty.volume_ml} ml` },
      { label: 'Xuất xứ', value: product.beauty.origin },
      { label: 'Hạn dùng', value: `${product.beauty.expiry_months} tháng` },
    ]
  }

  if (product.stationery) {
    return [
      { label: 'Thương hiệu', value: product.stationery.brand },
      { label: 'Số lượng', value: product.stationery.pack_quantity },
      { label: 'Chất liệu', value: product.stationery.material },
      { label: 'Màu sắc', value: product.stationery.color },
    ]
  }

  if (product.automotive) {
    return [
      { label: 'Thương hiệu', value: product.automotive.brand },
      { label: 'Tương thích', value: product.automotive.compatibility },
      { label: 'Chất liệu', value: product.automotive.material },
      { label: 'Bảo hành', value: `${product.automotive.warranty_months} tháng` },
    ]
  }

  return []
}

export const ProductDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const { user, isLoggedIn } = useAuthStore()
  const fetchCount = useCartStore((state) => state.fetchCount)
  const [product, setProduct] = useState<Product | null>(null)
  const [loading, setLoading] = useState(true)
  const [quantity, setQuantity] = useState(1)
  const [addingToCart, setAddingToCart] = useState(false)
  const [toast, setToast] = useState<{ message: string; type: 'success' | 'error' } | null>(null)
  
  const [isWishlisted, setIsWishlisted] = useState<boolean>(false)
  const [ratingInput, setRatingInput] = useState<number>(5)
  const [commentInput, setCommentInput] = useState<string>('')
  const [submittingReview, setSubmittingReview] = useState<boolean>(false)

  const [similar, setSimilar] = useState<Recommendation[]>([])
  const [trending, setTrending] = useState<Recommendation[]>([])

  const productId = Number(id)

  useEffect(() => {
    if (!productId) {
      setLoading(false)
      return
    }

    let isMounted = true
    setLoading(true)

    productApi
      .getProduct(productId)
      .then((response) => {
        if (isMounted) setProduct(response.data)
      })
      .catch((error) => {
        if (isMounted) {
          setToast({ message: getErrorMessage(error, 'Không thể tải thông tin sản phẩm.'), type: 'error' })
          setProduct(null)
        }
      })
      .finally(() => {
        if (isMounted) setLoading(false)
      })

    aiApi
      .getSimilar(productId)
      .then((response) => {
        if (isMounted) setSimilar(response.data.slice(0, 5))
      })
      .catch(() => {
        if (isMounted) setSimilar([])
      })

    aiApi
      .getTrending()
      .then((response) => {
        if (isMounted) setTrending(response.data.slice(0, 6))
      })
      .catch(() => {
        if (isMounted) setTrending([])
      })

    void aiApi.logInteraction({
      user_id: user?.id ?? 0,
      product_id: productId,
      action: 'view',
      session_id: getSessionId(),
      metadata: { source: 'product_detail' },
    })

    return () => { isMounted = false }
  }, [productId, user?.id])

  useEffect(() => {
    if (product) {
      setIsWishlisted(product.is_wishlisted || false)
    }
  }, [product])

  const handleWishlistToggle = async () => {
    if (!product) return
    if (!isLoggedIn) {
      setToast({ message: 'Vui lòng đăng nhập để thêm vào danh sách yêu thích.', type: 'error' })
      navigate('/login')
      return
    }
    try {
      const res = await productApi.toggleWishlist(product.id)
      setIsWishlisted(res.data.is_wishlisted)
      setToast({
        message: res.data.is_wishlisted ? 'Đã thêm vào danh sách yêu thích.' : 'Đã xoá khỏi danh sách yêu thích.',
        type: 'success'
      })
    } catch (err) {
      setToast({ message: 'Không thể cập nhật danh sách yêu thích.', type: 'error' })
    }
  }

  const handleReviewSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!product) return
    setSubmittingReview(true)
    try {
      const res = await productApi.addReview(product.id, ratingInput, commentInput)
      
      // Update reviews list locally
      setProduct({
        ...product,
        reviews: [res.data, ...(product.reviews || [])],
        rating: ((product.rating * product.review_count) + ratingInput) / (product.review_count + 1),
        review_count: product.review_count + 1
      })
      
      setToast({ message: 'Cảm ơn bạn đã đánh giá sản phẩm!', type: 'success' })
      setCommentInput('')
      setRatingInput(5)
    } catch (err) {
      console.error(err)
      setToast({ message: getErrorMessage(err, 'Không thể gửi đánh giá.'), type: 'error' })
    } finally {
      setSubmittingReview(false)
    }
  }

  const detailItems = useMemo(() => (product ? getProductDetails(product) : []), [product])

  const handleAddToCart = async () => {
    if (!product) return

    if (!isLoggedIn) {
      setToast({ message: 'Vui lòng đăng nhập để thêm vào giỏ hàng.', type: 'error' })
      navigate('/login')
      return
    }

    setAddingToCart(true)
    try {
      await cartApi.addToCart(product.id, quantity)
      await fetchCount()
      setToast({ message: 'Đã thêm sản phẩm vào giỏ hàng.', type: 'success' })
    } catch (error) {
      setToast({ message: getErrorMessage(error, 'Không thể thêm sản phẩm vào giỏ hàng.'), type: 'error' })
    } finally {
      setAddingToCart(false)
    }
  }

  if (loading) return <div className="pd-container"><Spinner size="lg" /></div>
  if (!product) return (
    <div className="pd-container text-center py-16">
      <h1 className="text-2xl font-bold">Không tìm thấy sản phẩm</h1>
      <Button className="mt-6" onClick={() => navigate('/')}>Quay về trang chủ</Button>
    </div>
  )

  const originalPrice = Number(product.price) * 1.15

  return (
    <div className="pd-container">
      {/* 1. Trending Products Strip */}
      {trending.length > 0 && (
        <div className="trending-section">
          <div className="trending-header">
            <div className="flex items-center gap-2">
              <span className="trending-title">🔥 Xu Hướng Mua Sắm</span>
              <span className="trending-sub"><span className="pulse-dot"></span> Cập nhật mỗi 5 phút · Dựa trên lượt xem &amp; mua trong 24h</span>
            </div>
            <Link to="/products" className="trending-see-all">Xem tất cả →</Link>
          </div>
          <div className="trending-strip">
            {trending.map((item, idx) => {
              const rankClass = idx === 0 ? 'r1' : idx === 1 ? 'r2' : idx === 2 ? 'r3' : 'rn'
              const price = Number(item.price)
              const original = price * 1.15
              return (
                <Link key={item.product_id} to={`/products/${item.product_id}`} className="t-card">
                  <div className={`t-rank ${rankClass}`}>#{idx + 1}</div>
                  <div className="t-img">
                    {item.image_url ? (
                      <img src={item.image_url} alt={item.name} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                    ) : (
                      <span style={{ fontSize: '32px' }}>💻</span>
                    )}
                  </div>
                  <div className="t-body">
                    <div className="t-brand">
                      {typeof item.category === 'object' && item.category ? (item.category as { name: string }).name : (item.category as string || 'TECH')}
                    </div>
                    <div className="t-name">{item.name}</div>
                    <div className="t-price">{price.toLocaleString('vi-VN')}₫</div>
                    {'interaction_count' in item && (item as any).interaction_count ? (
                      <div className="t-score">📈 Lượt tương tác: <span>{(item as any).interaction_count.toLocaleString('vi-VN')}</span></div>
                    ) : null}
                  </div>
                </Link>
              )
            })}
          </div>
        </div>
      )}

      {/* 2. Split Page Layout */}
      <div className="page-layout">
        {/* Left Column: Product Main Details */}
        <div className="product-main">
          {/* Breadcrumb */}
          <div className="breadcrumb">
            <Link to="/">Trang chủ</Link><span className="sep">›</span>
            <Link to="/products">Sản phẩm</Link><span className="sep">›</span>
            <span className="cur">{product.name}</span>
          </div>


          <div className="pd-main">
            <div className="pd-img-box">
              <img
                src={product.image_url || `https://picsum.photos/seed/${product.id}/800/800`}
                alt={product.name}
                style={{ width: '100%', height: '100%', objectFit: 'cover' }}
              />
            </div>

            <div className="pd-info">
              <div className="pi-badge">✓ Hàng chính hãng</div>
              <div className="pd-brand">{product.category.name}</div>
              <h1 className="pd-title">{product.name}</h1>
              
              <div className="pd-rating">
                <div className="stars">
                  <span className="star full">★</span><span className="star full">★</span><span className="star full">★</span><span className="star full">★</span><span className="star half">★</span>
                </div>
                <span className="rating-text" style={{ fontSize: '0.9rem' }}>{product.rating.toFixed(1)} ({product.review_count} đánh giá)</span>
              </div>

              <div className="pd-price-row">
                <div className="pd-price">{Number(product.price).toLocaleString('vi-VN')}₫</div>
                {product.original_price ? (
                  <>
                    <div className="pd-original">{Number(product.original_price).toLocaleString('vi-VN')}₫</div>
                    <span className="discount-tag">
                      -{Math.round((1 - Number(product.price) / Number(product.original_price)) * 100)}%
                    </span>
                  </>
                ) : null}
              </div>

              <div className="pd-stock">
                {product.stock > 0 ? `✓ Còn hàng (${product.stock})` : '✕ Tạm hết hàng'}
              </div>

              <div className="pd-desc">{product.description}</div>

              <div className="pd-actions">
                <div className="pd-qty">
                  <button onClick={() => setQuantity((c) => Math.max(1, c - 1))} disabled={product.stock === 0}>-</button>
                  <span>{quantity}</span>
                  <button onClick={() => setQuantity((c) => Math.min(product.stock || 1, c + 1))} disabled={product.stock === 0}>+</button>
                </div>
                <button className="pd-btn" onClick={() => void handleAddToCart()} disabled={product.stock === 0 || addingToCart}>
                  <ShoppingCart size={18} /> Thêm vào giỏ hàng
                </button>
                <button
                  className={`pd-wishlist-btn ${isWishlisted ? 'active' : ''}`}
                  onClick={() => void handleWishlistToggle()}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    background: isWishlisted ? 'rgba(239, 68, 68, 0.1)' : 'var(--surface-2)',
                    border: '1px solid',
                    borderColor: isWishlisted ? '#EF4444' : 'var(--border)',
                    borderRadius: '12px',
                    padding: '0 18px',
                    cursor: 'pointer',
                    transition: 'all 0.2s',
                    color: isWishlisted ? '#EF4444' : 'var(--text-1)'
                  }}
                  title="Yêu thích"
                >
                  <Heart size={20} fill={isWishlisted ? '#EF4444' : 'none'} color={isWishlisted ? '#EF4444' : 'currentColor'} />
                </button>
              </div>
            </div>
          </div>



          {/* Specs Details */}
          {detailItems.length > 0 && (
            <div className="pd-specs">
              <div className="pd-specs-title">Thông tin chi tiết</div>
              <div className="pd-specs-grid">
                {detailItems.map((item) => (
                  <div key={item.label} className="pd-spec-item">
                    <div className="pd-spec-label">{item.label}</div>
                    <div className="pd-spec-value">{detailValueToText(item.value)}</div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Reviews & Ratings */}
          <div className="pd-specs" style={{ marginTop: '32px' }}>
            <div className="pd-specs-title">Đánh giá từ khách hàng</div>
            
            {/* Review Form */}
            {isLoggedIn ? (
              <form onSubmit={handleReviewSubmit} style={{
                background: 'var(--surface-2)',
                border: '1px solid var(--border)',
                borderRadius: '12px',
                padding: '20px',
                marginBottom: '24px',
                display: 'flex',
                flexDirection: 'column',
                gap: '12px'
              }}>
                <div style={{ fontWeight: 600, color: 'var(--text-1)' }}>Viết đánh giá của bạn</div>
                
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <span style={{ fontSize: '0.9rem', color: 'var(--text-2)' }}>Số sao:</span>
                  <div style={{ display: 'flex', gap: '4px' }}>
                    {[1, 2, 3, 4, 5].map((star) => (
                      <span
                        key={star}
                        onClick={() => setRatingInput(star)}
                        style={{
                          fontSize: '1.5rem',
                          cursor: 'pointer',
                          color: star <= ratingInput ? '#F59E0B' : 'var(--text-3)',
                          userSelect: 'none'
                        }}
                      >
                        ★
                      </span>
                    ))}
                  </div>
                </div>

                <textarea
                  value={commentInput}
                  onChange={(e) => setCommentInput(e.target.value)}
                  placeholder="Chia sẻ nhận xét của bạn về sản phẩm này..."
                  required
                  rows={3}
                  style={{
                    width: '100%',
                    padding: '12px',
                    borderRadius: '8px',
                    border: '1px solid var(--border)',
                    background: 'var(--surface)',
                    color: 'var(--text-1)',
                    fontFamily: 'inherit',
                    resize: 'vertical',
                    outline: 'none'
                  }}
                />

                <button
                  type="submit"
                  disabled={submittingReview}
                  className="nav-btn nav-btn-primary"
                  style={{ alignSelf: 'flex-start', padding: '8px 20px', border: 'none', borderRadius: '8px', cursor: 'pointer' }}
                >
                  {submittingReview ? 'Đang gửi...' : 'Gửi đánh giá'}
                </button>
              </form>
            ) : (
              <div style={{
                padding: '16px',
                background: 'var(--surface-2)',
                borderRadius: '12px',
                textAlign: 'center',
                fontSize: '0.9rem',
                color: 'var(--text-2)',
                marginBottom: '24px'
              }}>
                Vui lòng <Link to="/login" style={{ color: 'var(--primary)', fontWeight: 600 }}>Đăng nhập</Link> để viết đánh giá cho sản phẩm này.
              </div>
            )}

            {/* Reviews List */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: '16px', marginTop: '16px' }}>
              {!product.reviews || product.reviews.length === 0 ? (
                <div style={{ color: 'var(--text-2)', fontSize: '0.9rem', fontStyle: 'italic', padding: '8px 0' }}>
                  Chưa có đánh giá nào cho sản phẩm này.
                </div>
              ) : (
                product.reviews.map((rev) => (
                  <div key={rev.id} style={{
                    padding: '16px',
                    background: 'var(--surface)',
                    border: '1px solid var(--border)',
                    borderRadius: '12px',
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '8px'
                  }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <div style={{ fontWeight: 600, color: 'var(--text-1)', fontSize: '0.95rem' }}>{rev.user_name}</div>
                      <div style={{ color: 'var(--text-3)', fontSize: '0.8rem' }}>
                        {new Date(rev.created_at).toLocaleDateString('vi-VN')}
                      </div>
                    </div>
                    
                    <div style={{ display: 'flex', gap: '2px' }}>
                      {Array.from({ length: 5 }).map((_, i) => (
                        <span
                          key={i}
                          style={{
                            color: i < rev.rating ? '#F59E0B' : 'var(--text-3)',
                            fontSize: '0.9rem'
                          }}
                        >
                          ★
                        </span>
                      ))}
                    </div>

                    <div style={{ color: 'var(--text-1)', fontSize: '0.9rem', lineHeight: 1.5 }}>
                      {rev.comment}
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>

        {/* Right Column: Sidebar Recommendations */}
        <aside className="sidebar">
          {similar.length > 0 && (
            <div className="sidebar-card">
              <div className="sb-header">
                <div>
                  <div className="sb-title">
                    🤖 Gợi ý cho bạn
                    <span className="hybrid-badge">HYBRID</span>
                  </div>
                  <div className="sb-sub">Collaborative + Content-Based · top_k=5</div>
                </div>
                <Link className="sb-see" to="/products">Xem tất →</Link>
              </div>

              {similar.map((item, idx) => {
                const scorePercent = Math.round((item.score || (0.89 - idx * 0.06)) * 100)
                const itemPrice = Number(item.price)
                const categoryText = typeof item.category === 'object' && item.category ? (item.category as { name: string }).name : (item.category as string || 'TECH')
                const itemReason = 'reason' in item && typeof (item as any).reason === 'string' ? (item as any).reason : null
                return (
                  <Link key={item.product_id} to={`/products/${item.product_id}`} className="sb-item">
                    <div className="sb-img">
                      {item.image_url ? (
                        <img src={item.image_url} alt={item.name} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                      ) : (
                        <span>💻</span>
                      )}
                    </div>
                    <div className="sb-item-info">
                      <div className="sb-item-brand">{categoryText}</div>
                      <div className="sb-item-name">{item.name}</div>
                      <div className="sb-item-price">{itemPrice.toLocaleString('vi-VN')}₫</div>
                      <div className="sb-score">
                        <span style={{ color: '#F59E0B' }}>★</span> 4.8 · Score:{' '}
                        <strong style={{ color: '#6366F1' }}>{(item.score || (0.89 - idx * 0.06)).toFixed(2)}</strong>
                      </div>
                      <div className="sb-score-bar">
                        <div className="sb-score-fill" style={{ width: `${scorePercent}%` }}></div>
                      </div>
                      <span className="reason-tag">
                        {itemReason || null}
                      </span>
                    </div>
                  </Link>
                )
              })}
            </div>
          )}

          {/* Quick Buy 1-Click checkout widget */}
          <div className="sidebar-card" style={{ padding: '14px 16px' }}>
            <div style={{ fontSize: '.8rem', fontWeight: 700, marginBottom: '10px' }}>⚡ Mua nhanh trong 1 click</div>
            <div style={{ fontSize: '.75rem', color: 'var(--text-2)', marginBottom: '10px' }}>Thanh toán MoMo / ZaloPay / COD</div>
            <button
              onClick={() => {
                void handleAddToCart()
                navigate('/cart')
              }}
              style={{
                width: '100%',
                background: 'linear-gradient(135deg,#F59E0B,#D97706)',
                color: '#fff',
                border: 'none',
                padding: '10px',
                borderRadius: '10px',
                fontWeight: 700,
                fontSize: '.85rem',
                cursor: 'pointer',
                fontFamily: 'inherit',
              }}
            >
              ⚡ Mua ngay
            </button>
          </div>
        </aside>
      </div>

      {toast && <Toast message={toast.message} type={toast.type} onClose={() => setToast(null)} />}
    </div>
  )
}
