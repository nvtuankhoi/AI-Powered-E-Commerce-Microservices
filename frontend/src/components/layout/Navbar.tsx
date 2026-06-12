import React, { useEffect, useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { ClipboardList, Heart, Home, LogOut, Search, Settings, ShoppingBag, ShoppingCart, User } from 'lucide-react'
import { authApi } from '../../api/authApi'
import { productApi } from '../../api/productApi'
import { useAuthStore } from '../../store/authStore'
import { useCartStore } from '../../store/cartStore'
import { Category } from '../../types'

export const Navbar: React.FC = () => {
  const { user, isLoggedIn, logout, refreshToken } = useAuthStore()
  const { cartCount, clearLocalCart } = useCartStore()
  const navigate = useNavigate()
  const { pathname, search: locationSearch } = useLocation()
  const [searchQuery, setSearchQuery] = useState('')
  const [categories, setCategories] = useState<Category[]>([])

  useEffect(() => {
    productApi.getCategories().then((r) => {
      const data = r.data
      setCategories(Array.isArray(data) ? data : (data as { results?: Category[] }).results ?? [])
    }).catch(() => setCategories([]))
  }, [])

  const handleLogout = async () => {
    try {
      if (refreshToken) await authApi.logout(refreshToken)
    } catch {}
    finally {
      logout()
      clearLocalCart()
      navigate('/login')
    }
  }

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault()
    const q = searchQuery.trim()
    if (q) {
      navigate(`/products?search=${encodeURIComponent(q)}`)
    } else {
      navigate('/products')
    }
  }

  const isAdmin = user?.role === 'admin' || user?.role === 'staff'

  // Get current category from URL params
  const urlParams = new URLSearchParams(locationSearch)
  const currentCategory = urlParams.get('category') || ''

  return (
    <header className="topbar">
      <div className="topbar-inner">
        <Link to="/" className="logo">
          <div className="logo-icon">
            <ShoppingBag size={18} color="#fff" />
          </div>
          <div className="logo-text">Tech<span>Shop</span></div>
        </Link>

        <form className="search-bar" onSubmit={handleSearch}>
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Tìm kiếm laptop, điện thoại, tai nghe..."
          />
          <button type="submit">
            <Search size={18} />
          </button>
        </form>

        <nav className="nav-actions">
          {isLoggedIn ? (
            <>
              <Link to="/profile" className="nav-btn">
                <User size={15} /> {user?.username ?? 'Tài khoản'}
              </Link>
              {isAdmin && (
                <Link to="/admin" className="nav-btn">
                  <Settings size={15} /> Admin
                </Link>
              )}
              <Link to="/orders" className="nav-btn">
                <ClipboardList size={15} /> Đơn hàng
              </Link>
              <Link to="/wishlist" className="nav-btn">
                <Heart size={15} color="#EF4444" fill="#EF4444" /> Yêu thích
              </Link>
              <button onClick={handleLogout} className="nav-btn nav-btn-danger">
                <LogOut size={15} /> Đăng xuất
              </button>
              <Link to="/cart" className="nav-btn cart">
                <ShoppingCart size={15} /> Giỏ hàng
                {cartCount > 0 && <span className="cart-count">{cartCount}</span>}
              </Link>
            </>
          ) : (
            <>
              <Link to="/login" className="nav-btn">
                <User size={15} /> Đăng nhập
              </Link>
              <Link to="/register" className="nav-btn nav-btn-primary">
                Đăng ký
              </Link>
              <Link to="/cart" className="nav-btn cart">
                <ShoppingCart size={15} /> Giỏ hàng
              </Link>
            </>
          )}
        </nav>
      </div>

      <div className="category-nav">
        <div className="category-nav-inner">
          <Link to="/" className={`cat-link ${pathname === '/' ? 'active' : ''}`}>
            Trang chủ
          </Link>
          <Link
            to="/products"
            className={`cat-link ${pathname.startsWith('/products') && !currentCategory ? 'active' : ''}`}
          >
            Tất cả sản phẩm
          </Link>
          {categories.slice(0, 8).map((cat) => (
            <Link
              key={cat.id}
              to={`/products?category=${cat.slug}`}
              className={`cat-link ${currentCategory === cat.slug ? 'active' : ''}`}
            >
              {cat.name}
            </Link>
          ))}
        </div>
      </div>
    </header>
  )
}
