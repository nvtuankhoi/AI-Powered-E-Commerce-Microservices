import React, { useCallback, useEffect, useState } from 'react'
import { adminApi } from '../../api/adminApi'
import { AdminLayout } from '../../components/layout/AdminLayout'
import { Button } from '../../components/ui/Button'
import { Spinner } from '../../components/ui/Spinner'
import { Toast } from '../../components/ui/Toast'
import { Order } from '../../types'

const STATUS_OPTIONS = [
  { value: 'pending', label: 'Chờ xác nhận', color: 'bg-yellow-100 text-yellow-700' },
  { value: 'confirmed', label: 'Đã xác nhận', color: 'bg-blue-100 text-blue-700' },
  { value: 'paid', label: 'Đã thanh toán', color: 'bg-teal-100 text-teal-700' },
  { value: 'shipping', label: 'Đang giao', color: 'bg-indigo-100 text-indigo-700' },
  { value: 'delivered', label: 'Đã giao', color: 'bg-green-100 text-green-700' },
  { value: 'cancelled', label: 'Đã huỷ', color: 'bg-red-100 text-red-700' },
]

const statusMeta = Object.fromEntries(STATUS_OPTIONS.map((s) => [s.value, s]))

export const AdminOrdersPage: React.FC = () => {
  const [orders, setOrders] = useState<Order[]>([])
  const [count, setCount] = useState(0)
  const [page, setPage] = useState(1)
  const [statusFilter, setStatusFilter] = useState('')
  const [loading, setLoading] = useState(true)
  const [updatingId, setUpdatingId] = useState<number | null>(null)
  const [toast, setToast] = useState<{ message: string; type: 'success' | 'error' } | null>(null)

  const fetchOrders = useCallback(async () => {
    setLoading(true)
    try {
      const res = await adminApi.getOrders({ page, status: statusFilter || undefined })
      setOrders(res.data.results || [])
      setCount(res.data.count || 0)
    } finally {
      setLoading(false)
    }
  }, [page, statusFilter])

  useEffect(() => { void fetchOrders() }, [fetchOrders])

  const updateStatus = async (order: Order, newStatus: string) => {
    setUpdatingId(order.id)
    try {
      const res = await adminApi.updateOrderStatus(order.id, newStatus)
      setOrders((prev) => prev.map((o) => o.id === order.id ? { ...o, status: newStatus as Order['status'] } : o))
      setToast({ message: `Đơn #${order.id} đã chuyển sang "${statusMeta[newStatus]?.label}"`, type: 'success' })
    } catch {
      setToast({ message: 'Cập nhật trạng thái thất bại.', type: 'error' })
    } finally {
      setUpdatingId(null)
    }
  }

  const totalPages = Math.max(1, Math.ceil(count / 20))

  return (
    <AdminLayout>
      <div className="mb-6 flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Quản lý đơn hàng</h1>
        <select
          value={statusFilter}
          onChange={(e) => { setStatusFilter(e.target.value); setPage(1) }}
          className="rounded-xl border px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
        >
          <option value="">Tất cả trạng thái</option>
          {STATUS_OPTIONS.map((s) => <option key={s.value} value={s.value}>{s.label}</option>)}
        </select>
      </div>

      {loading ? (
        <div className="flex justify-center py-20"><Spinner /></div>
      ) : (
        <>
          <div className="overflow-hidden rounded-2xl bg-white shadow-sm">
            <table className="w-full text-sm">
              <thead className="border-b bg-gray-50 text-left text-xs uppercase tracking-wider text-gray-500">
                <tr>
                  <th className="px-4 py-3">Đơn #</th>
                  <th className="px-4 py-3">User ID</th>
                  <th className="px-4 py-3">Tổng tiền</th>
                  <th className="px-4 py-3">Trạng thái</th>
                  <th className="px-4 py-3">Ngày tạo</th>
                  <th className="px-4 py-3">Chuyển trạng thái</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {orders.map((o) => (
                  <tr key={o.id} className="hover:bg-gray-50">
                    <td className="px-4 py-3 font-mono text-gray-400">#{o.id}</td>
                    <td className="px-4 py-3 text-gray-600">{o.user_id}</td>
                    <td className="px-4 py-3 font-medium text-gray-900">{Number(o.total_price).toLocaleString('vi-VN')}₫</td>
                    <td className="px-4 py-3">
                      <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${statusMeta[o.status]?.color || 'bg-gray-100 text-gray-600'}`}>
                        {statusMeta[o.status]?.label || o.status}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-gray-500 text-xs">{new Date(o.created_at).toLocaleDateString('vi-VN')}</td>
                    <td className="px-4 py-3">
                      {o.status !== 'delivered' && o.status !== 'cancelled' && (
                        <select
                          value={o.status}
                          disabled={updatingId === o.id}
                          onChange={(e) => void updateStatus(o, e.target.value)}
                          className="rounded-lg border px-2 py-1 text-xs focus:outline-none focus:ring-2 focus:ring-blue-500"
                        >
                          {STATUS_OPTIONS.filter((s) => s.value !== o.status).map((s) => (
                            <option key={s.value} value={s.value}>{s.label}</option>
                          ))}
                          <option value={o.status} disabled>{statusMeta[o.status]?.label} (hiện tại)</option>
                        </select>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="mt-4 flex items-center justify-between">
            <p className="text-sm text-gray-500">Trang {page} / {totalPages} ({count} đơn)</p>
            <div className="flex gap-3">
              <Button variant="secondary" disabled={page <= 1} onClick={() => setPage((p) => p - 1)} type="button">Trước</Button>
              <Button disabled={page >= totalPages} onClick={() => setPage((p) => p + 1)} type="button">Sau</Button>
            </div>
          </div>
        </>
      )}

      {toast && <Toast message={toast.message} type={toast.type} onClose={() => setToast(null)} />}
    </AdminLayout>
  )
}
