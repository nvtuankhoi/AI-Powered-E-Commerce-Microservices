import React, { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Heart, ShoppingBag } from 'lucide-react'
import { productApi } from '../api/productApi'
import { cartApi } from '../api/cartApi'
import { Product } from '../types'
import { ProductCard } from '../components/products/ProductCard'
import { SkeletonGrid } from '../components/ui/SkeletonCard'
import { useCartStore } from '../store/cartStore'

export const WishlistPage: React.FC = () => {
  const [wishlist, setWishlist] = useState<Product[]>([])
  const [loading, setLoading] = useState<boolean>(true)
  const [error, setError] = useState<string>('')
  const { fetchCount } = useCartStore()

  const fetchWishlist = async () => {
    try {
      setLoading(true)
      const res = await productApi.getWishlist()
      setWishlist(res.data)
      setError('')
    } catch (err) {
      console.error('Failed to fetch wishlist', err)
      setError('Không thể tải danh sách yêu thích. Vui lòng thử lại sau.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void fetchWishlist()
  }, [])

  const handleAddToCart = async (productId: number) => {
    try {
      await cartApi.addToCart(productId, 1)
      await fetchCount()
      alert('Đã thêm sản phẩm vào giỏ hàng!')
    } catch (err) {
      console.error('Failed to add item to cart', err)
      alert('Không thể thêm sản phẩm vào giỏ hàng.')
    }
  }

  return (
    <div className="container" style={{ padding: '40px 24px', maxWidth: '1280px', margin: '0 auto', minHeight: '70vh' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '32px' }}>
        <div style={{
          width: '44px', height: '44px',
          background: 'rgba(239, 68, 68, 0.1)',
          borderRadius: '12px',
          display: 'flex', alignItems: 'center', justifyContent: 'center'
        }}>
          <Heart size={22} color="#EF4444" fill="#EF4444" />
        </div>
        <div>
          <h1 style={{ fontSize: '1.75rem', fontWeight: 800, color: 'var(--text-1)' }}>Danh sách yêu thích</h1>
          <p style={{ color: 'var(--text-2)', fontSize: '0.9rem', marginTop: '2px' }}>
            Lưu giữ những sản phẩm bạn quan tâm để dễ dàng mua sắm sau này
          </p>
        </div>
      </div>

      {loading ? (
        <SkeletonGrid count={5} />
      ) : error ? (
        <div className="card" style={{ padding: '32px', textAlign: 'center', color: 'var(--danger)' }}>
          {error}
        </div>
      ) : wishlist.length === 0 ? (
        <div className="card" style={{
          padding: '64px 32px',
          textAlign: 'center',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: '16px'
        }}>
          <div style={{
            width: '80px', height: '80px',
            borderRadius: '50%',
            background: 'var(--surface-2)',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            color: 'var(--text-3)'
          }}>
            <ShoppingBag size={36} />
          </div>
          <div>
            <h3 style={{ fontSize: '1.25rem', fontWeight: 700, color: 'var(--text-1)' }}>Chưa có sản phẩm yêu thích</h3>
            <p style={{ color: 'var(--text-2)', fontSize: '0.9rem', marginTop: '6px', maxWidth: '360px', margin: '6px auto 0' }}>
              Hãy duyệt qua các sản phẩm của chúng tôi và nhấn nút trái tim để lưu lại tại đây!
            </p>
          </div>
          <Link to="/products" className="nav-btn nav-btn-primary" style={{ padding: '10px 24px', marginTop: '12px', textDecoration: 'none', display: 'inline-block' }}>
            Khám phá sản phẩm ngay
          </Link>
        </div>
      ) : (
        <div className="product-grid" style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fill, minmax(220px, 1fr))',
          gap: '24px'
        }}>
          {wishlist.map((product) => (
            <ProductCard
              key={product.id}
              product={product}
              onAddToCart={handleAddToCart}
            />
          ))}
        </div>
      )}
    </div>
  )
}
