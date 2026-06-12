import React, { useEffect, useState } from 'react'
import { ChevronDown, ChevronUp, ClipboardList, Truck } from 'lucide-react'
import { isAxiosError } from 'axios'
import { orderApi } from '../api/orderApi'
import { Button } from '../components/ui/Button'
import { Spinner } from '../components/ui/Spinner'
import { Toast } from '../components/ui/Toast'
import { Order, Shipment } from '../types'

const orderStatusStyles: Record<Order['status'], string> = {
  pending: 'bg-yellow-100 text-yellow-800',
  confirmed: 'bg-slate-100 text-slate-800',
  paid: 'bg-blue-100 text-blue-800',
  shipping: 'bg-purple-100 text-purple-800',
  delivered: 'bg-green-100 text-green-800',
  cancelled: 'bg-red-100 text-red-800',
}

const orderStatusLabels: Record<Order['status'], string> = {
  pending: 'Chờ xử lý',
  confirmed: 'Đã xác nhận',
  paid: 'Đã thanh toán',
  shipping: 'Đang giao',
  delivered: 'Đã giao',
  cancelled: 'Đã huỷ',
}

const shipmentStatusLabels: Record<string, string> = {
  pending: 'Chờ lấy hàng',
  processing: 'Đang xử lý tại kho',
  picked_up: 'Đã lấy hàng',
  in_transit: 'Đang vận chuyển',
  delivered: 'Đã giao thành công',
  failed: 'Giao thất bại',
  cancelled: 'Đã huỷ',
}

const shipmentStatusStyles: Record<string, string> = {
  pending: 'bg-yellow-50 text-yellow-700',
  processing: 'bg-blue-50 text-blue-700',
  picked_up: 'bg-indigo-50 text-indigo-700',
  in_transit: 'bg-purple-50 text-purple-700',
  delivered: 'bg-green-50 text-green-700',
  failed: 'bg-red-50 text-red-700',
  cancelled: 'bg-gray-100 text-gray-600',
}

const translateShipmentStatus = (status: string) => shipmentStatusLabels[status] ?? status

const getErrorMessage = (error: unknown, fallback: string) => {
  if (isAxiosError(error)) {
    const data = error.response?.data
    if (data && typeof data === 'object') {
      if ('message' in data && typeof data.message === 'string') {
        return data.message
      }
      if ('error' in data && typeof data.error === 'string') {
        return data.error
      }
      if ('detail' in data && typeof data.detail === 'string') {
        return data.detail
      }
    }
  }

  return fallback
}

export const OrderHistoryPage: React.FC = () => {
  const [orders, setOrders] = useState<Order[]>([])
  const [loading, setLoading] = useState(true)
  const [expandedOrderIds, setExpandedOrderIds] = useState<number[]>([])
  const [shipments, setShipments] = useState<Record<number, Shipment>>({})
  const [shipmentLoading, setShipmentLoading] = useState<Record<number, boolean>>({})
  const [toast, setToast] = useState<{ message: string; type: 'success' | 'error' } | null>(null)

  const fetchOrders = async () => {
    setLoading(true)
    try {
      const response = await orderApi.getOrders()
      // Support both paginated { results: [] } and plain array responses
      const data = response.data
      const orders = Array.isArray(data)
        ? data
        : Array.isArray((data as { results?: Order[] }).results)
          ? (data as { results: Order[] }).results
          : []
      setOrders(orders)
    } catch (error) {
      setToast({
        message: getErrorMessage(error, 'Không thể tải lịch sử đơn hàng.'),
        type: 'error',
      })
      setOrders([])
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void fetchOrders()
  }, [])

  const fetchShipment = async (orderId: number) => {
    setShipmentLoading((current) => ({ ...current, [orderId]: true }))
    try {
      const response = await orderApi.getShipmentStatus(orderId)
      setShipments((current) => ({ ...current, [orderId]: response.data }))
    } catch (error) {
      setToast({
        message: getErrorMessage(error, 'Không thể tải thông tin vận chuyển.'),
        type: 'error',
      })
    } finally {
      setShipmentLoading((current) => ({ ...current, [orderId]: false }))
    }
  }

  const toggleOrder = async (order: Order) => {
    const isExpanded = expandedOrderIds.includes(order.id)
    setExpandedOrderIds((current) =>
      isExpanded ? current.filter((orderId) => orderId !== order.id) : [...current, order.id],
    )

    if (!isExpanded && (order.status === 'paid' || order.status === 'shipping' || order.status === 'delivered') && !shipments[order.id]) {
      await fetchShipment(order.id)
    }
  }

  const handleCancelOrder = async (orderId: number) => {
    try {
      await orderApi.cancelOrder(orderId)
      await fetchOrders()
      setToast({ message: `Đã huỷ đơn hàng #${orderId}.`, type: 'success' })
    } catch (error) {
      setToast({
        message: getErrorMessage(error, 'Không thể huỷ đơn hàng này.'),
        type: 'error',
      })
    }
  }

  if (loading) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center">
        <Spinner size="lg" />
      </div>
    )
  }

  if (orders.length === 0) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-16 text-center">
        <div className="mx-auto flex h-20 w-20 items-center justify-center rounded-full bg-slate-100 text-slate-700">
          <ClipboardList size={36} />
        </div>
        <h1 className="mt-6 text-3xl font-bold text-gray-900">Bạn chưa có đơn hàng nào</h1>
        <p className="mt-3 text-gray-500">Các đơn hàng sau khi thanh toán sẽ xuất hiện tại đây.</p>
        {toast && <Toast message={toast.message} type={toast.type} onClose={() => setToast(null)} />}
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-6xl px-4 py-8 sm:px-6 lg:px-8">
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-gray-900">Lịch sử đơn hàng</h1>
        <p className="mt-2 text-sm text-gray-500">Theo dõi trạng thái và chi tiết từng đơn hàng của bạn.</p>
      </div>

      <div className="space-y-4">
        {orders.map((order) => {
          const isExpanded = expandedOrderIds.includes(order.id)
          const shipment = shipments[order.id]

          return (
            <section key={order.id} className="overflow-hidden rounded-3xl bg-white shadow-sm">
              <div className="flex flex-col gap-4 p-6 md:flex-row md:items-center md:justify-between">
                <div>
                  <div className="flex flex-wrap items-center gap-3">
                    <h2 className="text-lg font-bold text-gray-900">Đơn hàng #{order.id}</h2>
                    <span className={`rounded-full px-3 py-1 text-xs font-semibold ${orderStatusStyles[order.status]}`}>
                      {orderStatusLabels[order.status]}
                    </span>
                  </div>
                  <p className="mt-2 text-sm text-gray-500">
                    {new Date(order.created_at).toLocaleString('vi-VN')} · {order.items.length} sản phẩm
                  </p>
                  <p className="mt-1 text-sm text-gray-600">Giao đến: {order.shipping_name} — {order.shipping_phone}</p>
                </div>

                <div className="flex flex-wrap items-center gap-3">
                  <p className="text-lg font-bold text-slate-800">{Number(order.total_price).toLocaleString('vi-VN')}đ</p>
                  {order.status === 'pending' && (
                    <Button variant="danger" size="sm" onClick={() => handleCancelOrder(order.id)} type="button">
                      Huỷ đơn
                    </Button>
                  )}
                  <Button variant="ghost" onClick={() => void toggleOrder(order)} type="button">
                    {isExpanded ? <ChevronUp size={18} /> : <ChevronDown size={18} />}
                  </Button>
                </div>
              </div>

              {isExpanded && (
                <div className="border-t border-gray-100 px-6 pb-6 pt-5">
                  <div className="grid gap-3">
                    {order.items.map((item) => (
                      <div key={item.id} className="flex items-center gap-4 rounded-2xl border border-gray-100 p-4">
                        <img src={item.product_image} alt={item.product_name} className="h-16 w-16 rounded-xl object-cover" />
                        <div className="min-w-0 flex-1">
                          <p className="line-clamp-2 font-medium text-gray-900">{item.product_name}</p>
                          <p className="text-sm text-gray-500">Số lượng: {item.quantity}</p>
                        </div>
                        <p className="font-semibold text-gray-900">{Number(item.subtotal).toLocaleString('vi-VN')}đ</p>
                      </div>
                    ))}
                  </div>

                  {(order.status === 'paid' || order.status === 'shipping' || order.status === 'delivered') && (
                    <div className="mt-6 rounded-2xl bg-gray-50 p-5">
                      <div className="mb-4 flex items-center gap-2">
                        <Truck size={18} className="text-purple-600" />
                        <h3 className="font-semibold text-gray-900">Thông tin vận chuyển</h3>
                      </div>

                      {shipmentLoading[order.id] ? (
                        <div className="flex justify-center py-4">
                          <Spinner size="sm" />
                        </div>
                      ) : shipment ? (
                        <>
                          <div className="grid gap-2 text-sm text-gray-600 sm:grid-cols-3">
                            <p><span className="font-medium text-gray-900">Mã vận đơn:</span> {shipment.tracking_code}</p>
                            <p><span className="font-medium text-gray-900">Đơn vị:</span> {shipment.carrier}</p>
                            <p className="flex items-center gap-2">
                              <span className="font-medium text-gray-900">Trạng thái:</span>
                              <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${shipmentStatusStyles[shipment.status] ?? 'bg-gray-100 text-gray-600'}`}>
                                {translateShipmentStatus(shipment.status)}
                              </span>
                            </p>
                          </div>
                          {shipment.tracking_history.length > 0 && (
                            <div className="mt-4 space-y-3 border-l-2 border-purple-200 pl-4">
                              {shipment.tracking_history.map((entry) => (
                                <div key={entry.id} className="relative">
                                  <span className="absolute -left-[1.4rem] top-1.5 h-3 w-3 rounded-full bg-purple-400" />
                                  <p className="font-semibold text-gray-900">{translateShipmentStatus(entry.status)}</p>
                                  {entry.location && <p className="text-sm text-gray-500">📍 {entry.location}</p>}
                                  {entry.note && <p className="text-sm text-gray-500">{entry.note}</p>}
                                  <p className="text-xs text-gray-400">{new Date(entry.timestamp).toLocaleString('vi-VN')}</p>
                                </div>
                              ))}
                            </div>
                          )}
                        </>
                      ) : (
                        <p className="text-sm text-gray-500">Chưa có thông tin vận chuyển.</p>
                      )}
                    </div>
                  )}
                </div>
              )}
            </section>
          )
        })}
      </div>

      {toast && <Toast message={toast.message} type={toast.type} onClose={() => setToast(null)} />}
    </div>
  )
}
