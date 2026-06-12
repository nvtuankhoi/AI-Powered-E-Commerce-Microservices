import React, { useEffect } from 'react'
import { Navigate, Route, Routes } from 'react-router-dom'
import { authApi } from './api/authApi'
import { ChatWidget } from './components/ai/ChatWidget'
import { Footer } from './components/layout/Footer'
import { Navbar } from './components/layout/Navbar'
import { CartPage } from './pages/CartPage'
import { CheckoutPage } from './pages/CheckoutPage'
import { HomePage } from './pages/HomePage'
import { LoginPage } from './pages/LoginPage'
import { OrderHistoryPage } from './pages/OrderHistoryPage'
import { ProductDetailPage } from './pages/ProductDetailPage'
import { ProductsPage } from './pages/ProductsPage'
import { ProfilePage } from './pages/ProfilePage'
import { RegisterPage } from './pages/RegisterPage'
import { WishlistPage } from './pages/WishlistPage'
import { AdminDashboard } from './pages/admin/AdminDashboard'
import { AdminOrdersPage } from './pages/admin/AdminOrdersPage'
import { AdminProductsPage } from './pages/admin/AdminProductsPage'
import { AdminShippingPage } from './pages/admin/AdminShippingPage'
import { AdminUsersPage } from './pages/admin/AdminUsersPage'
import { useAuthStore } from './store/authStore'
import { useCartStore } from './store/cartStore'

const ProtectedRoute: React.FC<{ element: React.ReactElement }> = ({ element }) => {
  const { isLoggedIn } = useAuthStore()
  return isLoggedIn ? element : <Navigate to="/login" replace />
}

const AdminRoute: React.FC<{ element: React.ReactElement }> = ({ element }) => {
  const { isLoggedIn, user } = useAuthStore()
  if (!isLoggedIn) return <Navigate to="/login" replace />
  if (user?.role !== 'admin' && user?.role !== 'staff') return <Navigate to="/" replace />
  return element
}

const App: React.FC = () => {
  const { isLoggedIn, user, setUser } = useAuthStore()
  const { fetchCount } = useCartStore()

  useEffect(() => {
    if (!isLoggedIn) return
    void fetchCount()
    if (!user) {
      void authApi
        .getMe()
        .then((response) => setUser(response.data))
        .catch(() => {})
    }
  }, [fetchCount, isLoggedIn, setUser, user])

  return (
    <div className="flex min-h-screen flex-col" style={{ background: 'var(--bg)' }}>
      <Navbar />
      <main className="flex-1">
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/products" element={<ProductsPage />} />
          <Route path="/products/:id" element={<ProductDetailPage />} />
          <Route path="/cart" element={<ProtectedRoute element={<CartPage />} />} />
          <Route path="/checkout" element={<ProtectedRoute element={<CheckoutPage />} />} />
          <Route path="/orders" element={<ProtectedRoute element={<OrderHistoryPage />} />} />
          <Route path="/wishlist" element={<ProtectedRoute element={<WishlistPage />} />} />
          <Route path="/profile" element={<ProtectedRoute element={<ProfilePage />} />} />
          <Route path="/admin" element={<AdminRoute element={<AdminDashboard />} />} />
          <Route path="/admin/users" element={<AdminRoute element={<AdminUsersPage />} />} />
          <Route path="/admin/products" element={<AdminRoute element={<AdminProductsPage />} />} />
          <Route path="/admin/orders" element={<AdminRoute element={<AdminOrdersPage />} />} />
          <Route path="/admin/shipping" element={<AdminRoute element={<AdminShippingPage />} />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
      <Footer />
      <ChatWidget />
    </div>
  )
}

export default App
