import React, { useCallback, useEffect, useState } from 'react'
import { isAxiosError } from 'axios'
import { Link, useNavigate } from 'react-router-dom'
import { Award, Bot, ChevronLeft, ChevronRight, Cpu, Flame, RotateCcw, Shield, Sparkles, Truck } from 'lucide-react'
import { aiApi } from '../api/aiApi'
import { cartApi } from '../api/cartApi'
import { productApi } from '../api/productApi'
import { ProductCard } from '../components/products/ProductCard'
import { Toast } from '../components/ui/Toast'
import { useAuthStore } from '../store/authStore'
import { useCartStore } from '../store/cartStore'
import { Product, Recommendation } from '../types'
import './HomePage.css'

const getErrorMessage = (error: unknown, fallback: string) => {
  if (isAxiosError(error)) {
    const data = error.response?.data
    if (data && typeof data === 'object') {
      if ('message' in data && typeof data.message === 'string') {
        return data.message
      }
      if ('detail' in data && typeof data.detail === 'string') {
        return data.detail
      }
    }
  }
  return fallback
}

export const HomePage: React.FC = () => {
  const navigate = useNavigate()
  const { isLoggedIn, user } = useAuthStore()
  const fetchCount = useCartStore((state) => state.fetchCount)
  const [products, setProducts] = useState<Product[]>([])
  const [trendingProducts, setTrendingProducts] = useState<Recommendation[]>([])
  const [recommendations, setRecommendations] = useState<Recommendation[]>([])
  const [toast, setToast] = useState<{ message: string; type: 'success' | 'error' } | null>(null)
  
  const trendingRef = React.useRef<HTMLDivElement>(null)

  const scrollTrending = (direction: 'left' | 'right') => {
    if (trendingRef.current) {
      const { scrollLeft, clientWidth } = trendingRef.current
      const scrollAmount = clientWidth * 0.75
      trendingRef.current.scrollTo({
        left: direction === 'left' ? scrollLeft - scrollAmount : scrollLeft + scrollAmount,
        behavior: 'smooth'
      })
    }
  }

  useEffect(() => {
    void aiApi
      .getTrending()
      .then((response) => setTrendingProducts(response.data))
      .catch(() => setTrendingProducts([]))

    productApi
      .getProducts({ page: 1 })
      .then((response) => {
        setProducts(response.data.results)
      })
      .catch(() => setProducts([]))

    if (isLoggedIn && user?.id) {
      aiApi
        .getRecommendations(user.id)
        .then((response) => setRecommendations((response.data as any).recommendations || response.data))
        .catch(() => setRecommendations([]))
    }
  }, [isLoggedIn, user?.id])

  const handleAddToCart = async (productId: number) => {
    if (!isLoggedIn) {
      setToast({ message: 'Vui lòng đăng nhập để thêm sản phẩm vào giỏ hàng.', type: 'error' })
      navigate('/login')
      return
    }
    try {
      await cartApi.addToCart(productId, 1)
      await fetchCount()
      setToast({ message: 'Đã thêm sản phẩm vào giỏ hàng.', type: 'success' })
    } catch (error) {
      setToast({
        message: getErrorMessage(error, 'Không thể thêm sản phẩm vào giỏ hàng.'),
        type: 'error',
      })
    }
  }

  return (
    <>
      <section className="hero">
        <div className="hero-main">
          <div className="hero-tag">
            <span className="pulse-dot"></span>
            AI đang phân tích sở thích của bạn
          </div>
          <h1 className="hero-title">Mua sắm thông minh<br/>với <span>AI Cá Nhân Hóa</span></h1>
          <p className="hero-sub">Gợi ý sản phẩm được tối ưu theo hành vi mua sắm thực tế của bạn</p>
          <Link to="/products" className="hero-cta">
            <Sparkles size={16} /> Khám phá ngay
          </Link>
        </div>

        <div className="hero-side">
          <div className="hero-mini">
            <div className="hero-mini-icon purple"><Bot size={22} /></div>
            <div>
              <div className="hero-mini-label">Gợi ý cá nhân hóa</div>
              <div className="hero-mini-val">
                {recommendations.length > 0
                  ? `${recommendations.length} sản phẩm phù hợp`
                  : isLoggedIn ? 'Đang phân tích...' : 'Đăng nhập để xem'}
              </div>
            </div>
          </div>
          <div className="hero-mini">
            <div className="hero-mini-icon blue"><Cpu size={22} /></div>
            <div>
              <div className="hero-mini-label">Theo dõi hành vi</div>
              <div className="hero-mini-val">{user ? `Xin chào, ${user.first_name || user.username}!` : 'Hãy đăng nhập'}</div>
            </div>
          </div>
          <div className="hero-mini">
            <div className="hero-mini-icon green"><Sparkles size={22} /></div>
            <div>
              <div className="hero-mini-label">Độ chính xác gợi ý</div>
              <div className="hero-mini-val">AI Hybrid · 4 mô hình</div>
            </div>
          </div>
        </div>
      </section>

      <div className="features-bar">
        <div className="feature-card">
          <div className="feature-icon" style={{ background: '#EDE9FE', color: '#6366F1' }}><Truck size={22} /></div>
          <div>
            <div className="feature-title">Miễn phí vận chuyển</div>
            <div className="feature-desc">Đơn từ 500K trên toàn quốc</div>
          </div>
        </div>
        <div className="feature-card">
          <div className="feature-icon" style={{ background: '#D1FAE5', color: '#059669' }}><Shield size={22} /></div>
          <div>
            <div className="feature-title">Thanh toán bảo mật</div>
            <div className="feature-desc">COD, Momo, ZaloPay, thẻ</div>
          </div>
        </div>
        <div className="feature-card">
          <div className="feature-icon" style={{ background: '#DBEAFE', color: '#2563EB' }}><RotateCcw size={22} /></div>
          <div>
            <div className="feature-title">Đổi trả 30 ngày</div>
            <div className="feature-desc">Không câu hỏi, hoàn tiền nhanh</div>
          </div>
        </div>
        <div className="feature-card">
          <div className="feature-icon" style={{ background: '#FEF3C7', color: '#D97706' }}><Award size={22} /></div>
          <div>
            <div className="feature-title">Bảo hành chính hãng</div>
            <div className="feature-desc">12–24 tháng tại trung tâm</div>
          </div>
        </div>
      </div>

      {isLoggedIn && recommendations.length > 0 && (
        <section className="section">
          <div className="section-header">
            <div>
              <h2 className="section-title">
                <Bot size={22} style={{ verticalAlign: 'middle' }} /> Gợi ý cho bạn
                <span className="ai-chip"><Sparkles size={11} /> AI Powered</span>
              </h2>
              <p className="section-sub">Được cá nhân hóa dựa trên lịch sử xem và mua hàng của bạn</p>
            </div>
            <Link to="/products" className="see-all">Xem tất cả →</Link>
          </div>
          <div className="product-grid" style={{ gridTemplateColumns: 'repeat(5, 1fr)' }}>
            {recommendations.slice(0, 5).map((product) => (
              <ProductCard key={product.product_id} product={product} onAddToCart={handleAddToCart} />
            ))}
          </div>
        </section>
      )}

      {trendingProducts.length > 0 && (
        <section className="section">
          <div className="section-header">
            <div>
              <h2 className="section-title"><Flame size={22} style={{ verticalAlign: 'middle', color: '#EF4444' }} /> Sản phẩm bán chạy</h2>
              <p className="section-sub">Các sản phẩm được tương tác nhiều nhất thời điểm hiện tại.</p>
            </div>
            <div className="flex items-center gap-3">
              <div className="carousel-nav-buttons">
                <button onClick={() => scrollTrending('left')} className="carousel-nav-btn" aria-label="Previous">
                  <ChevronLeft size={18} />
                </button>
                <button onClick={() => scrollTrending('right')} className="carousel-nav-btn" aria-label="Next">
                  <ChevronRight size={18} />
                </button>
              </div>
              <Link to="/products" className="see-all">Xem tất cả →</Link>
            </div>
          </div>
          <div ref={trendingRef} className="trending-carousel scrollbar-hide">
            {trendingProducts.map((product) => (
              <div key={product.product_id} className="trending-carousel-item">
                <ProductCard product={product} onAddToCart={handleAddToCart} />
              </div>
            ))}
          </div>
        </section>
      )}

      <section className="section" style={{ marginBottom: '60px' }}>
        <div className="section-header">
          <div>
            <h2 className="section-title"><Cpu size={22} style={{ verticalAlign: 'middle' }} /> Danh sách sản phẩm</h2>
            <p className="section-sub">Khám phá hàng ngàn sản phẩm công nghệ mới nhất.</p>
          </div>
          <Link to="/products" className="see-all">Xem tất cả →</Link>
        </div>
        <div className="product-grid" style={{ gridTemplateColumns: 'repeat(5, 1fr)' }}>
          {products.slice(0, 10).map((product) => (
            <ProductCard key={product.id} product={product} onAddToCart={handleAddToCart} />
          ))}
        </div>
      </section>

      {toast && <Toast message={toast.message} type={toast.type} onClose={() => setToast(null)} />}
    </>
  )
}
