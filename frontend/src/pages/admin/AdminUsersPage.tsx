import React, { useCallback, useEffect, useState } from 'react'
import { adminApi } from '../../api/adminApi'
import { AdminLayout } from '../../components/layout/AdminLayout'
import { Button } from '../../components/ui/Button'
import { Spinner } from '../../components/ui/Spinner'
import { Toast } from '../../components/ui/Toast'
import { User } from '../../types'

const ROLE_COLORS: Record<string, string> = {
  admin: 'bg-red-100 text-red-700',
  staff: 'bg-yellow-100 text-yellow-700',
  customer: 'bg-green-100 text-green-700',
}

export const AdminUsersPage: React.FC = () => {
  const [users, setUsers] = useState<User[]>([])
  const [loading, setLoading] = useState(true)
  const [toast, setToast] = useState<{ message: string; type: 'success' | 'error' } | null>(null)
  const [search, setSearch] = useState('')

  const fetchUsers = useCallback(async () => {
    setLoading(true)
    try {
      const res = await adminApi.getUsers({ search: search || undefined })
      setUsers(Array.isArray(res.data) ? res.data : [])
    } finally {
      setLoading(false)
    }
  }, [search])

  useEffect(() => { void fetchUsers() }, [fetchUsers])

  const toggleActive = async (user: User) => {
    const currentActive = (user as any).is_active !== false
    try {
      await adminApi.updateUser(user.id, { is_active: !currentActive } as any)
      setUsers((prev) => prev.map((u) => u.id === user.id ? ({ ...u, is_active: !currentActive } as User) : u))
      setToast({ message: `Đã ${currentActive ? 'khoá' : 'mở khoá'} tài khoản ${user.username}`, type: 'success' })
    } catch {
      setToast({ message: 'Thao tác thất bại.', type: 'error' })
    }
  }

  return (
    <AdminLayout>
      <div className="mb-6 flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Quản lý người dùng</h1>
        <input
          type="text"
          placeholder="Tìm theo username/email..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="rounded-xl border px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 w-64"
        />
      </div>

      {loading ? (
        <div className="flex justify-center py-20"><Spinner /></div>
      ) : (
        <div className="overflow-hidden rounded-2xl bg-white shadow-sm">
          <table className="w-full text-sm">
            <thead className="border-b bg-gray-50 text-left text-xs uppercase tracking-wider text-gray-500">
              <tr>
                <th className="px-4 py-3">ID</th>
                <th className="px-4 py-3">Username</th>
                <th className="px-4 py-3">Email</th>
                <th className="px-4 py-3">Vai trò</th>
                <th className="px-4 py-3">Trạng thái</th>
                <th className="px-4 py-3">Thao tác</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {users.map((u) => (
                <tr key={u.id} className="hover:bg-gray-50">
                  <td className="px-4 py-3 font-mono text-gray-400">#{u.id}</td>
                  <td className="px-4 py-3 font-medium text-gray-900">{u.username}</td>
                  <td className="px-4 py-3 text-gray-600">{u.email}</td>
                  <td className="px-4 py-3">
                    <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${ROLE_COLORS[u.role] || 'bg-gray-100 text-gray-600'}`}>
                      {u.role}
                    </span>
                  </td>
                  <td className="px-4 py-3">
                    <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${(u as any).is_active !== false ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'}`}>
                      {(u as any).is_active !== false ? 'Hoạt động' : 'Đã khoá'}
                    </span>
                  </td>
                  <td className="px-4 py-3">
                    {u.role !== 'admin' && (
                      <Button variant="secondary" onClick={() => void toggleActive(u)} type="button" className="text-xs py-1 px-3">
                        {(u as any).is_active !== false ? 'Khoá' : 'Mở khoá'}
                      </Button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {toast && <Toast message={toast.message} type={toast.type} onClose={() => setToast(null)} />}
    </AdminLayout>
  )
}
