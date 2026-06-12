import React, { useCallback, useEffect, useState } from 'react'
import { Edit2, Plus, Trash2, X } from 'lucide-react'
import { adminApi } from '../../api/adminApi'
import { productApi } from '../../api/productApi'
import { AdminLayout } from '../../components/layout/AdminLayout'
import { Button } from '../../components/ui/Button'
import { Spinner } from '../../components/ui/Spinner'
import { Toast } from '../../components/ui/Toast'
import { Category, Product } from '../../types'

interface ProductFormData {
  name: string
  description: string
  price: string
  stock: string
  image_url: string
  category_id: string
}

const emptyForm: ProductFormData = { name: '', description: '', price: '', stock: '', image_url: '', category_id: '' }

export const AdminProductsPage: React.FC = () => {
  const [products, setProducts] = useState<Product[]>([])
  const [categories, setCategories] = useState<Category[]>([])
  const [count, setCount] = useState(0)
  const [page, setPage] = useState(1)
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)
  const [modal, setModal] = useState<'create' | 'edit' | null>(null)
  const [editTarget, setEditTarget] = useState<Product | null>(null)
  const [form, setForm] = useState<ProductFormData>(emptyForm)
  const [saving, setSaving] = useState(false)
  const [toast, setToast] = useState<{ message: string; type: 'success' | 'error' } | null>(null)

  useEffect(() => {
    productApi.getCategories().then((r) => {
      const d = r.data
      setCategories(Array.isArray(d) ? d : (d as any).results ?? [])
    }).catch(() => {})
  }, [])

  const fetchProducts = useCallback(async () => {
    setLoading(true)
    try {
      const res = await adminApi.getProducts({ page, search: search || undefined })
      setProducts(res.data.results || [])
      setCount(res.data.count || 0)
    } finally {
      setLoading(false)
    }
  }, [page, search])

  useEffect(() => { void fetchProducts() }, [fetchProducts])

  const openCreate = () => { setForm(emptyForm); setEditTarget(null); setModal('create') }
  const openEdit = (p: Product) => {
    setForm({
      name: p.name,
      description: p.description,
      price: String(p.price),
      stock: String(p.stock),
      image_url: p.image_url || '',
      category_id: String((p.category as any)?.id || ''),
    })
    setEditTarget(p)
    setModal('edit')
  }

  const handleSave = async () => {
    setSaving(true)
    try {
      const payload = {
        name: form.name,
        description: form.description,
        price: Number(form.price),
        stock: Number(form.stock),
        image_url: form.image_url,
        category_id: Number(form.category_id),
      }
      if (modal === 'create') {
        const res = await adminApi.createProduct(payload)
        setProducts((prev) => [res.data, ...prev])
        setToast({ message: 'Tạo sản phẩm thành công!', type: 'success' })
      } else if (editTarget) {
        const res = await adminApi.updateProduct(editTarget.id, payload)
        setProducts((prev) => prev.map((p) => p.id === editTarget.id ? res.data : p))
        setToast({ message: 'Cập nhật sản phẩm thành công!', type: 'success' })
      }
      setModal(null)
    } catch {
      setToast({ message: 'Lưu thất bại. Vui lòng thử lại.', type: 'error' })
    } finally {
      setSaving(false)
    }
  }

  const handleDelete = async (p: Product) => {
    if (!window.confirm(`Xoá sản phẩm "${p.name}"?`)) return
    try {
      await adminApi.deleteProduct(p.id)
      setProducts((prev) => prev.filter((x) => x.id !== p.id))
      setToast({ message: 'Đã xoá sản phẩm.', type: 'success' })
    } catch {
      setToast({ message: 'Xoá thất bại.', type: 'error' })
    }
  }

  const totalPages = Math.max(1, Math.ceil(count / 20))

  return (
    <AdminLayout>
      <div className="mb-6 flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Quản lý sản phẩm</h1>
        <div className="flex gap-3">
          <input
            type="text"
            placeholder="Tìm sản phẩm..."
            value={search}
            onChange={(e) => { setSearch(e.target.value); setPage(1) }}
            className="rounded-xl border px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 w-56"
          />
          <Button onClick={openCreate} type="button">
            <Plus size={16} className="mr-1" /> Thêm sản phẩm
          </Button>
        </div>
      </div>

      {loading ? (
        <div className="flex justify-center py-20"><Spinner /></div>
      ) : (
        <>
          <div className="overflow-hidden rounded-2xl bg-white shadow-sm">
            <table className="w-full text-sm">
              <thead className="border-b bg-gray-50 text-left text-xs uppercase tracking-wider text-gray-500">
                <tr>
                  <th className="px-4 py-3">ID</th>
                  <th className="px-4 py-3">Tên sản phẩm</th>
                  <th className="px-4 py-3">Danh mục</th>
                  <th className="px-4 py-3">Giá (₫)</th>
                  <th className="px-4 py-3">Tồn kho</th>
                  <th className="px-4 py-3">Thao tác</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {products.map((p) => (
                  <tr key={p.id} className="hover:bg-gray-50">
                    <td className="px-4 py-3 font-mono text-gray-400">#{p.id}</td>
                    <td className="px-4 py-3 font-medium text-gray-900 max-w-xs truncate">{p.name}</td>
                    <td className="px-4 py-3 text-gray-600">{(p.category as any)?.name}</td>
                    <td className="px-4 py-3 text-gray-700">{Number(p.price).toLocaleString('vi-VN')}</td>
                    <td className="px-4 py-3">
                      <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${p.stock > 0 ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'}`}>
                        {p.stock}
                      </span>
                    </td>
                    <td className="px-4 py-3">
                      <div className="flex gap-2">
                        <button onClick={() => openEdit(p)} className="rounded-lg p-1.5 text-blue-600 hover:bg-blue-50" title="Sửa">
                          <Edit2 size={15} />
                        </button>
                        <button onClick={() => void handleDelete(p)} className="rounded-lg p-1.5 text-red-600 hover:bg-red-50" title="Xoá">
                          <Trash2 size={15} />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="mt-4 flex items-center justify-between">
            <p className="text-sm text-gray-500">Trang {page} / {totalPages} ({count} sản phẩm)</p>
            <div className="flex gap-3">
              <Button variant="secondary" disabled={page <= 1} onClick={() => setPage((p) => p - 1)} type="button">Trước</Button>
              <Button disabled={page >= totalPages} onClick={() => setPage((p) => p + 1)} type="button">Sau</Button>
            </div>
          </div>
        </>
      )}

      {/* Modal */}
      {modal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
          <div className="w-full max-w-md rounded-2xl bg-white p-6 shadow-xl">
            <div className="mb-4 flex items-center justify-between">
              <h2 className="text-lg font-semibold">{modal === 'create' ? 'Thêm sản phẩm' : 'Sửa sản phẩm'}</h2>
              <button onClick={() => setModal(null)}><X size={20} /></button>
            </div>
            <div className="space-y-3">
              {(['name', 'description', 'price', 'stock', 'image_url'] as const).map((field) => (
                <div key={field}>
                  <label className="mb-1 block text-sm font-medium text-gray-700 capitalize">{field.replace('_', ' ')}</label>
                  <input
                    value={form[field]}
                    onChange={(e) => setForm((prev) => ({ ...prev, [field]: e.target.value }))}
                    className="w-full rounded-xl border px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                    type={['price', 'stock'].includes(field) ? 'number' : 'text'}
                  />
                </div>
              ))}
              <div>
                <label className="mb-1 block text-sm font-medium text-gray-700">Danh mục</label>
                <select
                  value={form.category_id}
                  onChange={(e) => setForm((prev) => ({ ...prev, category_id: e.target.value }))}
                  className="w-full rounded-xl border px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="">-- Chọn danh mục --</option>
                  {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
                </select>
              </div>
            </div>
            <div className="mt-5 flex gap-3">
              <Button variant="secondary" onClick={() => setModal(null)} type="button" className="flex-1">Huỷ</Button>
              <Button onClick={handleSave} loading={saving} type="button" className="flex-1">Lưu</Button>
            </div>
          </div>
        </div>
      )}

      {toast && <Toast message={toast.message} type={toast.type} onClose={() => setToast(null)} />}
    </AdminLayout>
  )
}
