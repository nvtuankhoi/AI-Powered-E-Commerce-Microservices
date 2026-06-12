import React, { useEffect, useState } from 'react'
import { ChevronDown, ChevronRight } from 'lucide-react'
import { adminApi } from '../../api/adminApi'
import { AdminLayout } from '../../components/layout/AdminLayout'
import { Spinner } from '../../components/ui/Spinner'
import { Toast } from '../../components/ui/Toast'

const SHIPMENT_STATUSES = [
  { value: 'pending', label: 'Chờ lấy hàng', color: 'bg-yellow-50 text-yellow-700' },
  { value: 'processing', label: 'Đang xử lý tại kho', color: 'bg-blue-50 text-blue-700' },
  { value: 'picked_up', label: 'Đã lấy hàng', color: 'bg-indigo-100 text-indigo-700' },
  { value: 'in_transit', label: 'Đang vận chuyển', color: 'bg-purple-100 text-purple-700' },
  { value: 'delivered', label: 'Đã giao thành công', color: 'bg-green-100 text-green-700' },
  { value: 'failed', label: 'Giao thất bại', color: 'bg-red-100 text-red-700' },
  { value: 'cancelled', label: 'Đã huỷ', color: 'bg-gray-100 text-gray-600' },
]

const statusMeta = Object.fromEntries(SHIPMENT_STATUSES.map((s) => [s.value, s]))

interface Shipment {
  id: number
  order_id: number
  tracking_code: string
  carrier: string
  status: string
  estimated_days: number
  address: string
  recipient_name: string
  recipient_phone: string
  tracking_history: Array<{ id: number; status: string; location: string; note: string; timestamp: string }>
}

export const AdminShippingPage: React.FC = () => {
  const [shipments, setShipments] = useState<Shipment[]>([])
  const [loading, setLoading] = useState(true)
  const [expanded, setExpanded] = useState<number | null>(null)
  const [updatingId, setUpdatingId] = useState<number | null>(null)
  const [statusInputs, setStatusInputs] = useState<Record<number, { status: string; location: string; note: string }>>({})
  const [toast, setToast] = useState<{ message: string; type: 'success' | 'error' } | null>(null)

  useEffect(() => {
    adminApi.getShipments().then((r) => {
      setShipments(r.data as Shipment[])
    }).catch(() => {}).finally(() => setLoading(false))
  }, [])

  const getInput = (id: number) => statusInputs[id] || { status: '', location: '', note: '' }
  const setInput = (id: number, field: string, value: string) =>
    setStatusInputs((prev) => ({ ...prev, [id]: { ...getInput(id), [field]: value } }))

  const handleUpdateStatus = async (shipment: Shipment) => {
    const input = getInput(shipment.id)
    if (!input.status) return
    setUpdatingId(shipment.id)
    try {
      await adminApi.updateShipmentStatus(shipment.id, {
        status: input.status,
        location: input.location || undefined,
        note: input.note || undefined,
      })
      setShipments((prev) => prev.map((s) =>
        s.id === shipment.id
          ? {
              ...s,
              status: input.status,
              tracking_history: [
                ...s.tracking_history,
                { id: Date.now(), status: input.status, location: input.location, note: input.note, timestamp: new Date().toISOString() },
              ],
            }
          : s
      ))
      setStatusInputs((prev) => ({ ...prev, [shipment.id]: { status: '', location: '', note: '' } }))
      setToast({ message: `Đã cập nhật trạng thái đơn giao #${shipment.id}`, type: 'success' })
    } catch {
      setToast({ message: 'Cập nhật thất bại.', type: 'error' })
    } finally {
      setUpdatingId(null)
    }
  }

  if (loading) return <AdminLayout><div className="flex justify-center py-20"><Spinner /></div></AdminLayout>

  return (
    <AdminLayout>
      <h1 className="mb-6 text-2xl font-bold text-gray-900">Quản lý vận chuyển</h1>
      <div className="space-y-3">
        {shipments.length === 0 && (
          <div className="rounded-2xl bg-white p-8 text-center text-sm text-gray-500 shadow-sm">Chưa có đơn vận chuyển nào.</div>
        )}
        {shipments.map((s) => (
          <div key={s.id} className="overflow-hidden rounded-2xl bg-white shadow-sm">
            {/* Header row */}
            <div
              className="flex cursor-pointer items-center gap-4 px-5 py-4 hover:bg-gray-50"
              onClick={() => setExpanded(expanded === s.id ? null : s.id)}
            >
              <span className="font-mono text-gray-400 text-sm">#{s.id}</span>
              <span className="font-semibold text-gray-900">{s.tracking_code}</span>
              <span className="text-sm text-gray-500">Đơn #{s.order_id}</span>
              <span className="ml-auto">
                <span className={`rounded-full px-3 py-0.5 text-xs font-medium ${statusMeta[s.status]?.color || 'bg-gray-100 text-gray-600'}`}>
                  {statusMeta[s.status]?.label || s.status}
                </span>
              </span>
              <span className="text-gray-400">{expanded === s.id ? <ChevronDown size={18} /> : <ChevronRight size={18} />}</span>
            </div>

            {/* Expanded content */}
            {expanded === s.id && (
              <div className="border-t bg-gray-50 p-5">
                <div className="mb-4 grid gap-3 sm:grid-cols-2 text-sm">
                  <div><span className="text-gray-500">Người nhận: </span><span className="font-medium">{s.recipient_name} — {s.recipient_phone}</span></div>
                  <div><span className="text-gray-500">Địa chỉ: </span><span className="font-medium">{s.address}</span></div>
                  <div><span className="text-gray-500">Dự kiến: </span><span className="font-medium">{s.estimated_days} ngày</span></div>
                </div>

                {/* Tracking history */}
                <div className="mb-4">
                  <p className="mb-2 text-sm font-semibold text-gray-700">Lịch sử vận chuyển</p>
                  <div className="space-y-2">
                    {s.tracking_history.map((t) => (
                      <div key={t.id} className="flex gap-3 text-sm">
                        <span className="text-gray-400 text-xs whitespace-nowrap">{new Date(t.timestamp).toLocaleString('vi-VN')}</span>
                        <span className={`rounded-full px-2 py-0.5 text-xs ${statusMeta[t.status]?.color || 'bg-gray-100 text-gray-600'}`}>{statusMeta[t.status]?.label || t.status}</span>
                        <span className="text-gray-600">{t.location} {t.note && `— ${t.note}`}</span>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Update status form */}
                {s.status !== 'delivered' && s.status !== 'cancelled' && (
                  <div className="rounded-xl border bg-white p-4">
                    <p className="mb-3 text-sm font-semibold text-gray-700">Cập nhật trạng thái</p>
                    <div className="grid gap-3 sm:grid-cols-3">
                      <select
                        value={getInput(s.id).status}
                        onChange={(e) => setInput(s.id, 'status', e.target.value)}
                        className="rounded-lg border px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-slate-500"
                      >
                        <option value="">-- Chọn trạng thái --</option>
                        {SHIPMENT_STATUSES.filter((st) => st.value !== s.status).map((st) => (
                          <option key={st.value} value={st.value}>{st.label}</option>
                        ))}
                      </select>
                      <input
                        placeholder="Địa điểm (VD: Hà Nội)"
                        value={getInput(s.id).location}
                        onChange={(e) => setInput(s.id, 'location', e.target.value)}
                        className="rounded-lg border px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-slate-500"
                      />
                      <input
                        placeholder="Ghi chú"
                        value={getInput(s.id).note}
                        onChange={(e) => setInput(s.id, 'note', e.target.value)}
                        className="rounded-lg border px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-slate-500"
                      />
                    </div>
                    <button
                      onClick={() => void handleUpdateStatus(s)}
                      disabled={!getInput(s.id).status || updatingId === s.id}
                      className="mt-3 rounded-xl bg-slate-800 px-5 py-2 text-sm font-medium text-white hover:bg-slate-700 disabled:opacity-50"
                    >
                      {updatingId === s.id ? 'Đang cập nhật...' : 'Cập nhật'}
                    </button>
                  </div>
                )}
              </div>
            )}
          </div>
        ))}
      </div>

      {toast && <Toast message={toast.message} type={toast.type} onClose={() => setToast(null)} />}
    </AdminLayout>
  )
}

