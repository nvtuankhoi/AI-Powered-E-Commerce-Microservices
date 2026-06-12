import React from 'react'
import { Link, useLocation } from 'react-router-dom'
import { ClipboardList, LayoutDashboard, Package2, PackageCheck, Users2 } from 'lucide-react'

const NAV_ITEMS = [
  { path: '/admin', label: 'Dashboard', icon: LayoutDashboard, exact: true },
  { path: '/admin/users', label: 'Người dùng', icon: Users2 },
  { path: '/admin/products', label: 'Sản phẩm', icon: Package2 },
  { path: '/admin/orders', label: 'Đơn hàng', icon: ClipboardList },
  { path: '/admin/shipping', label: 'Vận chuyển', icon: PackageCheck },
]

export const AdminLayout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const location = useLocation()

  return (
    <div className="flex min-h-[calc(100vh-4rem)]">
      {/* Sidebar */}
      <aside className="w-56 shrink-0 border-r border-gray-200 bg-white shadow-sm">
        <div className="p-4">
          <p className="mb-3 text-[11px] font-bold uppercase tracking-widest text-gray-400">Quản trị viên</p>
          <nav className="space-y-0.5">
            {NAV_ITEMS.map((item) => {
              const active = item.exact ? location.pathname === item.path : location.pathname.startsWith(item.path)
              return (
                <Link
                  key={item.path}
                  to={item.path}
                  className={`flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-all ${
                    active
                      ? 'bg-blue-50 text-blue-700 shadow-sm ring-1 ring-blue-100'
                      : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'
                  }`}
                >
                  <item.icon size={17} className={active ? 'text-blue-600' : 'text-gray-400'} />
                  {item.label}
                </Link>
              )
            })}
          </nav>
        </div>
      </aside>

      {/* Content */}
      <main className="flex-1 overflow-auto bg-gray-50/60 p-6">
        {children}
      </main>
    </div>
  )
}

