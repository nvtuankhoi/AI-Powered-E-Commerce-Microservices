import React, { useEffect, useState } from 'react'
import { isAxiosError } from 'axios'
import { ShoppingBag, ShoppingCart } from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import { cartApi } from '../api/cartApi'
import { CartItemComponent } from '../components/cart/CartItem'
import { Button } from '../components/ui/Button'
import { Spinner } from '../components/ui/Spinner'
import { Toast } from '../components/ui/Toast'
import { useCartStore } from '../store/cartStore'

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

export const CartPage: React.FC = () => {
  const navigate = useNavigate()
  const { cart, loading, fetchCart, fetchCount } = useCartStore()
  const [updatingId, setUpdatingId] = useState<number | null>(null)
  const [toast, setToast] = useState<{ message: string; type: 'success' | 'error' } | null>(null)

  useEffect(() => {
    void fetchCart()
  }, [fetchCart])

  const refreshCart = async () => {
    await Promise.all([fetchCart(), fetchCount()])
  }

  const handleUpdateQuantity = async (itemId: number, quantity: number) => {
    setUpdatingId(itemId)
    try {
      await cartApi.updateCart(itemId, quantity)
      await refreshCart()
    } catch (error) {
      setToast({
        message: getErrorMessage(error, 'Không thể cập nhật số lượng sản phẩm.'),
        type: 'error',
      })
    } finally {
      setUpdatingId(null)
    }
  }

  const handleRemoveItem = async (itemId: number) => {
    setUpdatingId(itemId)
    try {
      await cartApi.removeItem(itemId)
      await refreshCart()
      setToast({ message: 'Đã xoá sản phẩm khỏi giỏ hàng.', type: 'success' })
    } catch (error) {
      setToast({
        message: getErrorMessage(error, 'Không thể xoá sản phẩm khỏi giỏ hàng.'),
        type: 'error',
      })
    } finally {
      setUpdatingId(null)
    }
  }

  if (loading && !cart) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center">
        <Spinner size="lg" />
      </div>
    )
  }

  if (!cart || cart.items.length === 0) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-16 text-center">
        <div className="mx-auto flex h-20 w-20 items-center justify-center rounded-full bg-slate-100 text-slate-700">
          <ShoppingCart size={36} />
        </div>
        <h1 className="mt-6 text-3xl font-bold text-gray-900">Giỏ hàng của bạn đang trống</h1>
        <p className="mt-3 text-gray-500">Hãy khám phá thêm sản phẩm để bắt đầu đơn hàng mới.</p>
        <Button className="mt-6" onClick={() => navigate('/')} type="button">
          Tiếp tục mua sắm
        </Button>
        {toast && <Toast message={toast.message} type={toast.type} onClose={() => setToast(null)} />}
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <div className="grid gap-8 lg:grid-cols-[1fr_22rem]">
        <section className="rounded-3xl bg-white p-6 shadow-sm">
          <div className="mb-6 flex items-center gap-3">
            <ShoppingBag className="text-slate-700" size={24} />
            <div>
              <h1 className="text-2xl font-bold text-gray-900">Giỏ hàng của bạn</h1>
              <p className="text-sm text-gray-500">{cart.total_items} sản phẩm đang chờ thanh toán.</p>
            </div>
          </div>

          <div>
            {cart.items.map((item) => (
              <div key={item.id} className={updatingId === item.id ? 'opacity-60' : ''}>
                <CartItemComponent item={item} onUpdate={handleUpdateQuantity} onRemove={handleRemoveItem} />
              </div>
            ))}
          </div>
        </section>

        <aside className="h-fit rounded-3xl bg-white p-6 shadow-sm">
          <h2 className="text-xl font-bold text-gray-900">Tóm tắt đơn hàng</h2>
          <div className="mt-4 space-y-3 text-sm text-gray-600">
            <div className="flex items-center justify-between">
              <span>Tổng số lượng</span>
              <span>{cart.total_items}</span>
            </div>
            <div className="flex items-center justify-between">
              <span>Tạm tính</span>
              <span>{Number(cart.total_price).toLocaleString('vi-VN')}đ</span>
            </div>
            <div className="flex items-center justify-between border-t border-gray-100 pt-3 text-base font-semibold text-gray-900">
              <span>Tổng thanh toán</span>
              <span className="font-bold text-slate-800">{Number(cart.total_price).toLocaleString('vi-VN')}đ</span>
            </div>
          </div>

          <div className="mt-6 space-y-3">
            <Button className="w-full justify-center" onClick={() => navigate('/checkout')} type="button">
              Thanh toán
            </Button>
            <Button variant="secondary" className="w-full justify-center" onClick={() => navigate('/')} type="button">
              Tiếp tục mua sắm
            </Button>
          </div>
        </aside>
      </div>

      {toast && <Toast message={toast.message} type={toast.type} onClose={() => setToast(null)} />}
    </div>
  )
}
