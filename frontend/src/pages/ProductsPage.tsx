import React, { useCallback, useEffect, useMemo, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { Filter, SlidersHorizontal, X } from 'lucide-react'
import { cartApi } from '../api/cartApi'
import { productApi } from '../api/productApi'
import { CategoryFilter } from '../components/products/CategoryFilter'
import { ProductGrid } from '../components/products/ProductGrid'
import { SearchBar } from '../components/products/SearchBar'
import { Button } from '../components/ui/Button'
import { Toast } from '../components/ui/Toast'
import { useAuthStore } from '../store/authStore'
import { useCartStore } from '../store/cartStore'
import { Category, Product } from '../types'

const SORT_OPTIONS = [
  { value: '-created_at', label: 'Mới nhất' },
  { value: 'price', label: 'Giá tăng dần' },
  { value: '-price', label: 'Giá giảm dần' },
  { value: '-rating', label: 'Đánh giá cao nhất' },
  { value: '-review_count', label: 'Nhiều đánh giá nhất' },
]

export const ProductsPage: React.FC = () => {
  const navigate = useNavigate()
  const [searchParams, setSearchParams] = useSearchParams()
  const { isLoggedIn } = useAuthStore()
  const { fetchCount } = useCartStore()

  const search = searchParams.get('search') || ''
  const category = searchParams.get('category') || ''
  const ordering = searchParams.get('ordering') || '-created_at'
  const minPrice = searchParams.get('min_price') || ''
  const maxPrice = searchParams.get('max_price') || ''
  const page = parseInt(searchParams.get('page') || '1', 10)

  const [categories, setCategories] = useState<Category[]>([])
  const [products, setProducts] = useState<Product[]>([])
  const [count, setCount] = useState(0)
  const [hasNext, setHasNext] = useState(false)
  const [hasPrev, setHasPrev] = useState(false)
  const [loading, setLoading] = useState(true)
  const [toast, setToast] = useState<{ message: string; type: 'success' | 'error' } | null>(null)
  const [showFilters, setShowFilters] = useState(false)
  const [localMin, setLocalMin] = useState(minPrice)
  const [localMax, setLocalMax] = useState(maxPrice)

  useEffect(() => {
    productApi.getCategories().then((r) => {
      const data = r.data
      setCategories(Array.isArray(data) ? data : (data as { results?: Category[] }).results ?? [])
    }).catch(() => {})
  }, [])

  useEffect(() => {
    let mounted = true
    setLoading(true)
    const params: Record<string, string | number | undefined> = {
      search: search || undefined,
      category: category || undefined,
      ordering,
      min_price: minPrice ? Number(minPrice) : undefined,
      max_price: maxPrice ? Number(maxPrice) : undefined,
      page,
    }
    productApi.getProducts(params as any).then((r) => {
      if (!mounted) return
      setProducts(r.data.results)
      setCount(r.data.count)
      setHasNext(Boolean(r.data.next))
      setHasPrev(Boolean(r.data.previous))
    }).catch(() => {
      if (mounted) { setProducts([]); setCount(0); setHasNext(false); setHasPrev(false) }
    }).finally(() => { if (mounted) setLoading(false) })
    return () => { mounted = false }
  }, [search, category, ordering, minPrice, maxPrice, page])

  const totalPages = useMemo(() => Math.max(1, Math.ceil(count / 20)), [count])

  const updateParam = useCallback((key: string, value: string) => {
    setSearchParams((prev) => {
      const next = new URLSearchParams(prev)
      if (value) next.set(key, value); else next.delete(key)
      next.delete('page')
      return next
    })
  }, [setSearchParams])

  const applyPriceFilter = () => {
    setSearchParams((prev) => {
      const next = new URLSearchParams(prev)
      if (localMin) next.set('min_price', localMin); else next.delete('min_price')
      if (localMax) next.set('max_price', localMax); else next.delete('max_price')
      next.delete('page')
      return next
    })
  }

  const clearFilters = () => {
    setLocalMin('')
    setLocalMax('')
    setSearchParams({})
  }

  const hasActiveFilters = search || category || minPrice || maxPrice || ordering !== '-created_at'

  const handleAddToCart = async (productId: number) => {
    if (!isLoggedIn) { navigate('/login'); return }
    try {
      await cartApi.addToCart(productId, 1)
      await fetchCount()
      setToast({ message: 'Đã thêm vào giỏ hàng!', type: 'success' })
    } catch {
      setToast({ message: 'Không thể thêm vào giỏ hàng.', type: 'error' })
    }
  }

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      {/* Header */}
      <div className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Sản phẩm</h1>
          <p className="mt-1 text-sm text-gray-500">{count.toLocaleString('vi-VN')} sản phẩm</p>
        </div>
        <div className="flex gap-3">
          {hasActiveFilters && (
            <Button variant="secondary" onClick={clearFilters} type="button">
              <X size={16} className="mr-1" /> Xoá bộ lọc
            </Button>
          )}
          <Button variant="secondary" onClick={() => setShowFilters(!showFilters)} type="button" className="lg:hidden">
            <SlidersHorizontal size={16} className="mr-1" /> Lọc
          </Button>
        </div>
      </div>

      <div className="flex gap-6">
        {/* Sidebar */}
        <aside className={`${showFilters ? 'block' : 'hidden'} lg:block w-64 shrink-0 space-y-6`}>
          {/* Search */}
          <div className="rounded-2xl bg-white p-4 shadow-sm">
            <h3 className="mb-3 font-semibold text-gray-800">Tìm kiếm</h3>
            <SearchBar value={search} onChange={(v) => updateParam('search', v)} placeholder="Tên sản phẩm..." />
          </div>

          {/* Categories */}
          <div className="rounded-2xl bg-white p-4 shadow-sm">
            <h3 className="mb-3 font-semibold text-gray-800">Danh mục</h3>
            <div className="flex flex-col gap-1">
              <button
                onClick={() => updateParam('category', '')}
                className={`rounded-lg px-3 py-2 text-left text-sm transition-colors ${!category ? 'bg-slate-100 text-slate-800 font-medium' : 'hover:bg-gray-100 text-gray-600'}`}
              >
                Tất cả
              </button>
              {categories.map((cat) => (
                <button
                  key={cat.id}
                  onClick={() => updateParam('category', cat.slug)}
                  className={`rounded-lg px-3 py-2 text-left text-sm transition-colors ${category === cat.slug ? 'bg-slate-100 text-slate-800 font-medium' : 'hover:bg-gray-100 text-gray-600'}`}
                >
                  {cat.name}
                </button>
              ))}
            </div>
          </div>

          {/* Price range */}
          <div className="rounded-2xl bg-white p-4 shadow-sm">
            <h3 className="mb-3 font-semibold text-gray-800">Khoảng giá (₫)</h3>
            <div className="flex gap-2">
              <input
                type="number"
                placeholder="Từ"
                value={localMin}
                onChange={(e) => setLocalMin(e.target.value)}
                className="w-full rounded-lg border px-3 py-2 text-sm"
                min={0}
              />
              <input
                type="number"
                placeholder="Đến"
                value={localMax}
                onChange={(e) => setLocalMax(e.target.value)}
                className="w-full rounded-lg border px-3 py-2 text-sm"
                min={0}
              />
            </div>
            <Button onClick={applyPriceFilter} className="mt-3 w-full" type="button">
              Áp dụng
            </Button>
          </div>

          {/* Sort */}
          <div className="rounded-2xl bg-white p-4 shadow-sm">
            <h3 className="mb-3 font-semibold text-gray-800">Sắp xếp</h3>
            <select
              value={ordering}
              onChange={(e) => updateParam('ordering', e.target.value)}
              className="w-full rounded-lg border px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-slate-500"
            >
              {SORT_OPTIONS.map((opt) => (
                <option key={opt.value} value={opt.value}>{opt.label}</option>
              ))}
            </select>
          </div>
        </aside>

        {/* Main */}
        <div className="flex-1">
          {/* Active filters row */}
          {(category || minPrice || maxPrice || ordering !== '-created_at') && (
            <div className="mb-4 flex flex-wrap gap-2">
              {category && (
                <span className="flex items-center gap-1 rounded-full bg-slate-100 px-3 py-1 text-sm text-slate-700">
                  {categories.find((c) => c.slug === category)?.name || category}
                  <button onClick={() => updateParam('category', '')}><X size={12} /></button>
                </span>
              )}
              {(minPrice || maxPrice) && (
                <span className="flex items-center gap-1 rounded-full bg-green-100 px-3 py-1 text-sm text-green-700">
                  {minPrice && `Từ ${Number(minPrice).toLocaleString('vi-VN')}₫`}
                  {minPrice && maxPrice && ' – '}
                  {maxPrice && `Đến ${Number(maxPrice).toLocaleString('vi-VN')}₫`}
                  <button onClick={() => { setLocalMin(''); setLocalMax(''); setSearchParams((p) => { const n = new URLSearchParams(p); n.delete('min_price'); n.delete('max_price'); return n }) }}><X size={12} /></button>
                </span>
              )}
              {ordering !== '-created_at' && (
                <span className="flex items-center gap-1 rounded-full bg-purple-100 px-3 py-1 text-sm text-purple-700">
                  {SORT_OPTIONS.find((o) => o.value === ordering)?.label}
                  <button onClick={() => updateParam('ordering', '-created_at')}><X size={12} /></button>
                </span>
              )}
            </div>
          )}

          <ProductGrid products={products} loading={loading} onAddToCart={handleAddToCart} />

          {/* Pagination */}
          <div className="mt-6 flex items-center justify-between">
            <p className="text-sm text-gray-500">Trang {page} / {totalPages}</p>
            <div className="flex gap-3">
              <Button
                variant="secondary"
                disabled={!hasPrev}
                onClick={() => setSearchParams((p) => { const n = new URLSearchParams(p); n.set('page', String(page - 1)); return n })}
                type="button"
              >
                Trang trước
              </Button>
              <Button
                disabled={!hasNext}
                onClick={() => setSearchParams((p) => { const n = new URLSearchParams(p); n.set('page', String(page + 1)); return n })}
                type="button"
              >
                Trang sau
              </Button>
            </div>
          </div>
        </div>
      </div>

      {toast && <Toast message={toast.message} type={toast.type} onClose={() => setToast(null)} />}
    </div>
  )
}
