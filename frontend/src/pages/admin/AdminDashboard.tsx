import React, { useEffect, useState } from 'react'
import { BarChart2, Box, DollarSign, ShoppingBag, TrendingUp, Users } from 'lucide-react'
import { adminApi } from '../../api/adminApi'
import { productApi } from '../../api/productApi'
import { AdminLayout } from '../../components/layout/AdminLayout'
import { Spinner } from '../../components/ui/Spinner'

// ─── Types ───────────────────────────────────────────────────────────────────
interface TopProduct {
  product_id: number
  total_score: number
  name?: string
}

interface OrderStat {
  status: string
  count: number
  total_revenue: number
}

// ─── Stat Card ───────────────────────────────────────────────────────────────
interface StatCardProps {
  label: string
  value: string | number
  sub?: string
  icon: React.ElementType
  gradient: string
  iconColor: string
}

const StatCard: React.FC<StatCardProps> = ({ label, value, sub, icon: Icon, gradient, iconColor }) => (
  <div
    className="rounded-2xl p-6 shadow-sm relative overflow-hidden"
    style={{ background: 'var(--surface)' }}
  >
    {/* Decorative gradient blob */}
    <div
      style={{
        position: 'absolute', top: -20, right: -20,
        width: 90, height: 90, borderRadius: '50%',
        background: gradient, opacity: 0.12,
      }}
    />
    <div
      className="mb-3 inline-flex rounded-xl p-3"
      style={{ background: gradient + '22' }}
    >
      <Icon size={22} style={{ color: iconColor }} />
    </div>
    <p className="text-sm text-gray-500">{label}</p>
    <p className="mt-1 text-3xl font-bold text-gray-900">{value}</p>
    {sub && <p className="mt-1 text-xs text-gray-400">{sub}</p>}
  </div>
)

// ─── Bar Chart (SVG thuần, không cần thư viện) ────────────────────────────────
const ORDER_STATUS_CONFIG: Record<string, { label: string; color: string }> = {
  pending:   { label: 'Chờ xử lý',     color: '#F59E0B' },
  confirmed: { label: 'Đã xác nhận',   color: '#3B82F6' },
  paid:      { label: 'Đã thanh toán', color: '#06B6D4' },
  shipping:  { label: 'Đang giao',     color: '#8B5CF6' },
  delivered: { label: 'Đã giao',       color: '#10B981' },
  cancelled: { label: 'Đã huỷ',        color: '#EF4444' },
}

const OrderStatusChart: React.FC<{ stats: OrderStat[] }> = ({ stats }) => {
  if (stats.length === 0) {
    return <p className="text-sm text-gray-500">Chưa có dữ liệu đơn hàng.</p>
  }

  const maxCount = Math.max(...stats.map((s) => s.count), 1)
  const chartH = 160
  const barW = 44
  const gap = 12
  const totalW = stats.length * (barW + gap)

  return (
    <div style={{ overflowX: 'auto' }}>
      <svg
        width={Math.max(totalW, 400)}
        height={chartH + 60}
        style={{ display: 'block' }}
        role="img"
        aria-label="Biểu đồ đơn hàng theo trạng thái"
      >
        {/* Horizontal guide lines */}
        {[0, 0.25, 0.5, 0.75, 1].map((frac) => {
          const y = chartH - frac * chartH
          return (
            <line
              key={frac}
              x1={0} y1={y} x2={totalW} y2={y}
              stroke="var(--border, #E5E7EB)" strokeWidth={1} strokeDasharray="4 4"
            />
          )
        })}

        {stats.map((s, i) => {
          const cfg = ORDER_STATUS_CONFIG[s.status] || { label: s.status, color: '#6B7280' }
          const barH = Math.max((s.count / maxCount) * chartH, 4)
          const x = i * (barW + gap)
          const y = chartH - barH

          return (
            <g key={s.status} transform={`translate(${x}, 0)`}>
              {/* Bar with rounded top */}
              <rect
                x={0} y={y}
                width={barW} height={barH}
                rx={6} ry={6}
                fill={cfg.color}
                opacity={0.9}
              />
              {/* Count label on top */}
              <text
                x={barW / 2} y={y - 6}
                textAnchor="middle"
                fontSize={11}
                fontWeight={700}
                fill="var(--text-1, #111827)"
              >
                {s.count}
              </text>
              {/* Status label below */}
              <text
                x={barW / 2} y={chartH + 18}
                textAnchor="middle"
                fontSize={10}
                fill="var(--text-2, #6B7280)"
              >
                {cfg.label.split(' ').map((word, wi) => (
                  <tspan key={wi} x={barW / 2} dy={wi === 0 ? 0 : 13}>{word}</tspan>
                ))}
              </text>
            </g>
          )
        })}
      </svg>

      {/* Legend */}
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px 16px', marginTop: 8 }}>
        {stats.map((s) => {
          const cfg = ORDER_STATUS_CONFIG[s.status] || { label: s.status, color: '#6B7280' }
          return (
            <div key={s.status} style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: 12, color: 'var(--text-2)' }}>
              <span style={{ width: 10, height: 10, borderRadius: 3, background: cfg.color, display: 'inline-block' }} />
              {cfg.label}: <strong style={{ color: 'var(--text-1)' }}>{s.count}</strong>
            </div>
          )
        })}
      </div>
    </div>
  )
}

// ─── Revenue Donut (mini SVG) ─────────────────────────────────────────────────
const RevenueByStatus: React.FC<{ stats: OrderStat[] }> = ({ stats }) => {
  const revenueStats = stats.filter((s) => s.total_revenue > 0)
  if (revenueStats.length === 0) return null

  const totalRevenue = revenueStats.reduce((sum, s) => sum + s.total_revenue, 0)
  const r = 54
  const cx = 70
  const cy = 70
  let angle = -Math.PI / 2

  const slices = revenueStats.map((s) => {
    const pct = s.total_revenue / totalRevenue
    const startAngle = angle
    angle += pct * 2 * Math.PI
    const endAngle = angle
    const cfg = ORDER_STATUS_CONFIG[s.status] || { label: s.status, color: '#6B7280' }
    const x1 = cx + r * Math.cos(startAngle)
    const y1 = cy + r * Math.sin(startAngle)
    const x2 = cx + r * Math.cos(endAngle)
    const y2 = cy + r * Math.sin(endAngle)
    const largeArc = pct > 0.5 ? 1 : 0
    return { ...cfg, pct, d: `M${cx},${cy} L${x1},${y1} A${r},${r} 0 ${largeArc},1 ${x2},${y2} Z`, revenue: s.total_revenue }
  })

  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 20, flexWrap: 'wrap' }}>
      <svg width={140} height={140} viewBox="0 0 140 140">
        {slices.map((s, i) => (
          <path key={i} d={s.d} fill={s.color} opacity={0.9} />
        ))}
        {/* Donut hole */}
        <circle cx={cx} cy={cy} r={30} fill="var(--surface, #fff)" />
        <text x={cx} y={cy - 4} textAnchor="middle" fontSize={9} fill="var(--text-2)">Doanh thu</text>
        <text x={cx} y={cy + 10} textAnchor="middle" fontSize={8} fontWeight={700} fill="var(--text-1)">
          {(totalRevenue / 1_000_000).toFixed(1)}M₫
        </text>
      </svg>
      <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
        {slices.map((s, i) => (
          <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: 12 }}>
            <span style={{ width: 10, height: 10, borderRadius: 3, background: s.color, display: 'inline-block', flexShrink: 0 }} />
            <span style={{ color: 'var(--text-2)' }}>{s.label}:</span>
            <strong style={{ color: 'var(--text-1)' }}>{s.revenue.toLocaleString('vi-VN')}₫</strong>
            <span style={{ color: 'var(--text-3)', fontSize: 11 }}>({(s.pct * 100).toFixed(1)}%)</span>
          </div>
        ))}
      </div>
    </div>
  )
}

// ─── Main Dashboard ───────────────────────────────────────────────────────────
export const AdminDashboard: React.FC = () => {
  const [userCount, setUserCount] = useState<number>(0)
  const [productCount, setProductCount] = useState<number>(0)
  const [orderCount, setOrderCount] = useState<number>(0)
  const [totalRevenue, setTotalRevenue] = useState<number>(0)
  const [pendingCount, setPendingCount] = useState<number>(0)
  const [shippingCount, setShippingCount] = useState<number>(0)
  const [topProducts, setTopProducts] = useState<TopProduct[]>([])
  const [orderStats, setOrderStats] = useState<OrderStat[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchAll = async () => {
      try {
        const [usersRes, productsRes, ordersRes, topRes, statsRes] = await Promise.allSettled([
          adminApi.getUsers(),
          adminApi.getProducts(),
          adminApi.getOrders(),
          adminApi.getTopProducts(10),
          adminApi.getOrderStats(),
        ])

        if (usersRes.status === 'fulfilled') {
          setUserCount(Array.isArray(usersRes.value.data) ? usersRes.value.data.length : 0)
        }
        if (productsRes.status === 'fulfilled') {
          setProductCount(productsRes.value.data.count || 0)
        }
        if (ordersRes.status === 'fulfilled') {
          setOrderCount(ordersRes.value.data.count || 0)
        }
        if (topRes.status === 'fulfilled') {
          const topData = topRes.value.data.slice(0, 10)

          // Fetch tên sản phẩm thật cho các product_id chưa có name
          const enriched = await Promise.all(
            topData.map(async (p) => {
              if (p.name) return p
              try {
                const res = await productApi.getProduct(p.product_id)
                return { ...p, name: res.data.name }
              } catch {
                return p
              }
            })
          )
          setTopProducts(enriched)
        }
        if (statsRes.status === 'fulfilled') {
          const stats = statsRes.value.data
          setOrderStats(stats)
          // Tính tổng doanh thu từ delivered orders
          const revenue = stats
            .filter((s) => ['paid', 'shipping', 'delivered'].includes(s.status))
            .reduce((sum, s) => sum + (s.total_revenue || 0), 0)
          setTotalRevenue(revenue)
          setPendingCount(stats.find((s) => s.status === 'pending')?.count || 0)
          setShippingCount(stats.find((s) => s.status === 'shipping')?.count || 0)
        } else {
          // Fallback: tính từ tổng đơn nếu stats API không có
          const ordersData = ordersRes.status === 'fulfilled' ? ordersRes.value.data : null
          if (ordersData) {
            // Tạo mock stats từ dữ liệu có sẵn
            setOrderStats([])
          }
        }
      } finally {
        setLoading(false)
      }
    }
    void fetchAll()
  }, [])

  if (loading) {
    return (
      <AdminLayout>
        <div className="flex justify-center py-20"><Spinner /></div>
      </AdminLayout>
    )
  }

  return (
    <AdminLayout>
      <h1 className="mb-2 text-2xl font-bold text-gray-900">Dashboard</h1>
      <p className="mb-6 text-sm text-gray-500">Tổng quan hoạt động hệ thống</p>

      {/* ── Stat Cards ── */}
      <div className="mb-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard
          label="Tổng người dùng"
          value={userCount.toLocaleString('vi-VN')}
          icon={Users}
          gradient="linear-gradient(135deg,#6366F1,#818CF8)"
          iconColor="#6366F1"
        />
        <StatCard
          label="Tổng sản phẩm"
          value={productCount.toLocaleString('vi-VN')}
          icon={Box}
          gradient="linear-gradient(135deg,#10B981,#34D399)"
          iconColor="#10B981"
        />
        <StatCard
          label="Tổng đơn hàng"
          value={orderCount.toLocaleString('vi-VN')}
          sub={pendingCount > 0 ? `${pendingCount} đơn chờ xử lý` : undefined}
          icon={ShoppingBag}
          gradient="linear-gradient(135deg,#8B5CF6,#A78BFA)"
          iconColor="#8B5CF6"
        />
        <StatCard
          label="Doanh thu ước tính"
          value={totalRevenue > 0 ? `${(totalRevenue / 1_000_000).toFixed(1)}M₫` : '—'}
          sub={shippingCount > 0 ? `${shippingCount} đơn đang giao` : undefined}
          icon={DollarSign}
          gradient="linear-gradient(135deg,#F59E0B,#FCD34D)"
          iconColor="#D97706"
        />
      </div>

      {/* ── Charts Row ── */}
      <div className="mb-6 grid gap-6 lg:grid-cols-[1fr_auto]">
        {/* Bar Chart — đơn theo trạng thái */}
        <div className="rounded-2xl p-6 shadow-sm" style={{ background: 'var(--surface)' }}>
          <h2 className="mb-4 flex items-center gap-2 text-lg font-semibold text-gray-900">
            <BarChart2 size={20} className="text-indigo-500" />
            Đơn hàng theo trạng thái
          </h2>
          {orderStats.length > 0 ? (
            <OrderStatusChart stats={orderStats} />
          ) : (
            <div className="py-8 text-center text-sm text-gray-400">
              <p className="mb-2 text-3xl">📊</p>
              <p>Chưa có dữ liệu thống kê đơn hàng.</p>
              <p className="mt-1 text-xs">API <code>/orders/stats/</code> chưa trả về dữ liệu.</p>
            </div>
          )}
        </div>

        {/* Donut Chart — doanh thu */}
        {orderStats.some((s) => s.total_revenue > 0) && (
          <div className="rounded-2xl p-6 shadow-sm" style={{ background: 'var(--surface)', minWidth: 340 }}>
            <h2 className="mb-4 flex items-center gap-2 text-lg font-semibold text-gray-900">
              <TrendingUp size={20} className="text-emerald-500" />
              Phân bổ doanh thu
            </h2>
            <RevenueByStatus stats={orderStats} />
          </div>
        )}
      </div>

      {/* ── Top Products ── */}
      <div className="rounded-2xl p-6 shadow-sm" style={{ background: 'var(--surface)' }}>
        <h2 className="mb-4 flex items-center gap-2 text-lg font-semibold text-gray-900">
          <BarChart2 size={20} className="text-orange-500" />
          Top sản phẩm tương tác nhiều nhất
        </h2>
        {topProducts.length === 0 ? (
          <p className="text-sm text-gray-500">Chưa có dữ liệu tương tác.</p>
        ) : (
          <div className="space-y-2">
            {topProducts.map((p, i) => {
              const maxScore = topProducts[0]?.total_score || 1
              const pct = Math.round((p.total_score / maxScore) * 100)
              const rankColors = ['#F59E0B', '#9CA3AF', '#CD7F32']
              const rankColor = rankColors[i] || 'var(--text-3)'
              return (
                <div key={p.product_id} className="flex items-center gap-3 rounded-xl px-4 py-3" style={{ background: 'var(--surface-2)' }}>
                  {/* Rank badge */}
                  <span
                    className="w-7 h-7 flex items-center justify-center rounded-full text-xs font-bold flex-shrink-0"
                    style={{ background: i < 3 ? rankColor + '22' : 'var(--surface-3)', color: i < 3 ? rankColor : 'var(--text-3)' }}
                  >
                    {i + 1}
                  </span>

                  {/* Name & progress bar */}
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center justify-between mb-1">
                      <span className="text-sm font-medium text-gray-700 truncate">
                        {/* Hiển thị tên thật thay vì "Product #42" */}
                        {p.name || `Sản phẩm #${p.product_id}`}
                      </span>
                      <span className="ml-2 text-xs text-gray-400 flex-shrink-0">
                        ID #{p.product_id}
                      </span>
                    </div>
                    {/* Progress bar */}
                    <div className="h-1.5 w-full rounded-full" style={{ background: 'var(--surface-3)' }}>
                      <div
                        className="h-1.5 rounded-full transition-all duration-500"
                        style={{ width: `${pct}%`, background: i < 3 ? rankColor : '#6366F1' }}
                      />
                    </div>
                  </div>

                  {/* Score badge */}
                  <span
                    className="rounded-full px-3 py-0.5 text-xs font-medium flex-shrink-0"
                    style={{ background: '#FEF3C7', color: '#D97706' }}
                  >
                    {p.total_score?.toFixed(1)} pts
                  </span>
                </div>
              )
            })}
          </div>
        )}
      </div>
    </AdminLayout>
  )
}
