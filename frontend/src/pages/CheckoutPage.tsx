import React, { useEffect, useState } from 'react'
import { isAxiosError } from 'axios'
import { useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { z } from 'zod'
import { zodResolver } from '@hookform/resolvers/zod'
import { orderApi } from '../api/orderApi'
import { Button } from '../components/ui/Button'
import { Spinner } from '../components/ui/Spinner'
import { Toast } from '../components/ui/Toast'
import { useCartStore } from '../store/cartStore'

const checkoutSchema = z.object({
  shipping_name: z.string().min(2, 'Vui lòng nhập tên người nhận'),
  shipping_phone: z.string().min(8, 'Số điện thoại không hợp lệ'),
  shipping_address: z.string().min(8, 'Vui lòng nhập địa chỉ giao hàng chi tiết'),
  payment_method: z.enum(['cod', 'credit_card', 'momo', 'zalopay', 'e_wallet', 'bank_transfer']),
  note: z.string().optional(),
})

type CheckoutFormValues = z.infer<typeof checkoutSchema>

const paymentOptions: Array<{ value: CheckoutFormValues['payment_method']; label: string; description: string }> = [
  { value: 'cod', label: 'COD', description: 'Thanh toán khi nhận hàng' },
  { value: 'credit_card', label: 'Credit Card', description: 'Visa / MasterCard / JCB' },
  { value: 'momo', label: 'MoMo', description: 'Ví điện tử MoMo' },
  { value: 'zalopay', label: 'ZaloPay', description: 'Thanh toán qua ZaloPay' },
  { value: 'e_wallet', label: 'E-Wallet', description: 'Ví điện tử khác' },
  { value: 'bank_transfer', label: 'Bank Transfer', description: 'Chuyển khoản ngân hàng' },
]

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

const inputClassName =
  'w-full rounded-xl border border-gray-300 px-4 py-3 focus:border-transparent focus:outline-none focus:ring-2 focus:ring-blue-500'

export const CheckoutPage: React.FC = () => {
  const navigate = useNavigate()
  const { cart, loading, fetchCart, fetchCount, clearLocalCart } = useCartStore()
  const [submitting, setSubmitting] = useState(false)
  const [paymentError, setPaymentError] = useState('')
  const [successInfo, setSuccessInfo] = useState<{ orderId: number; trackingCode: string | null } | null>(null)
  const [toast, setToast] = useState<{ message: string; type: 'success' | 'error' } | null>(null)

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<CheckoutFormValues>({
    resolver: zodResolver(checkoutSchema),
    defaultValues: {
      shipping_name: '',
      shipping_phone: '',
      shipping_address: '',
      payment_method: 'cod',
      note: '',
    },
  })

  useEffect(() => {
    void fetchCart()
  }, [fetchCart])

  const onSubmit = async (values: CheckoutFormValues) => {
    setSubmitting(true)
    setPaymentError('')

    try {
      const response = await orderApi.createOrder(values)
      const orderId = response.data.order.id
      const trackingCode = response.data.tracking_code ?? null

      clearLocalCart()
      await fetchCount()
      setSuccessInfo({ orderId, trackingCode })
      setToast({
        message: `Đặt hàng thành công #${orderId}${trackingCode ? ` — Mã vận đơn: ${trackingCode}` : ''}`,
        type: 'success',
      })

      window.setTimeout(() => {
        navigate('/orders', { replace: true })
      }, 1400)
    } catch (error) {
      if (isAxiosError(error) && error.response?.status === 402) {
        const orderId =
          error.response.data && typeof error.response.data === 'object' && 'order_id' in error.response.data
            ? Number(error.response.data.order_id)
            : undefined
        setPaymentError(
          `${getErrorMessage(error, 'Thanh toán thất bại. Vui lòng chọn phương thức khác.')}${
            orderId ? ` (Mã đơn: #${orderId})` : ''
          }`,
        )
      } else {
        setToast({
          message: getErrorMessage(error, 'Không thể tạo đơn hàng. Vui lòng thử lại.'),
          type: 'error',
        })
      }
    } finally {
      setSubmitting(false)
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
        <h1 className="text-3xl font-bold text-gray-900">Chưa có sản phẩm để thanh toán</h1>
        <p className="mt-3 text-gray-500">Giỏ hàng của bạn hiện đang trống.</p>
        <Button className="mt-6" onClick={() => navigate('/')} type="button">
          Quay lại mua sắm
        </Button>
        {toast && <Toast message={toast.message} type={toast.type} onClose={() => setToast(null)} />}
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <div className="grid gap-8 lg:grid-cols-[1fr_24rem]">
        <section className="rounded-3xl bg-white p-6 shadow-sm">
          <h1 className="text-2xl font-bold text-gray-900">Thanh toán</h1>
          <p className="mt-1 text-sm text-gray-500">Hoàn tất thông tin giao hàng và chọn phương thức thanh toán.</p>

          {successInfo && (
            <div className="mt-6 rounded-2xl border border-green-200 bg-green-50 p-4 text-sm text-green-700">
              Đặt hàng thành công! Mã đơn hàng <strong>#{successInfo.orderId}</strong>
              {successInfo.trackingCode ? (
                <>
                  {' '}
                  — Mã vận đơn <strong>{successInfo.trackingCode}</strong>
                </>
              ) : null}
            </div>
          )}

          {paymentError && (
            <div className="mt-6 rounded-2xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">{paymentError}</div>
          )}

          <form onSubmit={handleSubmit(onSubmit)} className="mt-6 space-y-6">
            <div className="grid gap-5 md:grid-cols-2">
              <div>
                <label htmlFor="shipping_name" className="mb-2 block text-sm font-medium text-gray-700">
                  Tên người nhận
                </label>
                <input id="shipping_name" className={inputClassName} {...register('shipping_name')} />
                {errors.shipping_name && <p className="mt-1 text-sm text-red-600">{errors.shipping_name.message}</p>}
              </div>
              <div>
                <label htmlFor="shipping_phone" className="mb-2 block text-sm font-medium text-gray-700">
                  Số điện thoại
                </label>
                <input id="shipping_phone" className={inputClassName} {...register('shipping_phone')} />
                {errors.shipping_phone && (
                  <p className="mt-1 text-sm text-red-600">{errors.shipping_phone.message}</p>
                )}
              </div>
            </div>

            <div>
              <label htmlFor="shipping_address" className="mb-2 block text-sm font-medium text-gray-700">
                Địa chỉ giao hàng
              </label>
              <textarea
                id="shipping_address"
                rows={4}
                className={inputClassName}
                {...register('shipping_address')}
              />
              {errors.shipping_address && (
                <p className="mt-1 text-sm text-red-600">{errors.shipping_address.message}</p>
              )}
            </div>

            <div>
              <label htmlFor="note" className="mb-2 block text-sm font-medium text-gray-700">
                Ghi chú
              </label>
              <textarea id="note" rows={3} className={inputClassName} {...register('note')} />
            </div>

            <div>
              <p className="mb-3 text-sm font-medium text-gray-700">Phương thức thanh toán</p>
              <div className="grid gap-3 sm:grid-cols-2">
                {paymentOptions.map((option) => (
                  <label
                    key={option.value}
                    className="flex cursor-pointer items-start gap-3 rounded-2xl border border-gray-200 p-4 transition-colors hover:border-blue-400"
                  >
                    <input type="radio" value={option.value} className="mt-1" {...register('payment_method')} />
                    <div>
                      <p className="font-medium text-gray-900">{option.label}</p>
                      <p className="text-sm text-gray-500">{option.description}</p>
                    </div>
                  </label>
                ))}
              </div>
              {errors.payment_method && <p className="mt-1 text-sm text-red-600">{errors.payment_method.message}</p>}
            </div>

            <Button type="submit" loading={submitting} className="w-full justify-center sm:w-auto">
              Đặt hàng ngay
            </Button>
          </form>
        </section>

        <aside className="h-fit rounded-3xl bg-white p-6 shadow-sm">
          <h2 className="text-xl font-bold text-gray-900">Tóm tắt đơn hàng</h2>
          <div className="mt-4 space-y-4">
            {cart.items.map((item) => (
              <div key={item.id} className="flex items-center gap-3">
                <img src={item.product_image} alt={item.product_name} className="h-14 w-14 rounded-lg object-cover" />
                <div className="min-w-0 flex-1">
                  <p className="line-clamp-2 text-sm font-medium text-gray-800">{item.product_name}</p>
                  <p className="text-xs text-gray-500">SL: {item.quantity}</p>
                </div>
                <p className="text-sm font-semibold text-gray-900">{Number(item.subtotal).toLocaleString('vi-VN')}đ</p>
              </div>
            ))}
          </div>

          <div className="mt-6 space-y-3 border-t border-gray-100 pt-4 text-sm text-gray-600">
            <div className="flex items-center justify-between">
              <span>Tổng sản phẩm</span>
              <span>{cart.total_items}</span>
            </div>
            <div className="flex items-center justify-between font-semibold text-gray-900">
              <span>Tổng thanh toán</span>
              <span className="font-bold text-slate-800">{Number(cart.total_price).toLocaleString('vi-VN')}đ</span>
            </div>
          </div>
        </aside>
      </div>

      {toast && <Toast message={toast.message} type={toast.type} onClose={() => setToast(null)} />}
    </div>
  )
}
