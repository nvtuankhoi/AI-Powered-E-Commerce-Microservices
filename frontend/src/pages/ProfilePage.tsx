import React, { useState } from 'react'
import { useForm } from 'react-hook-form'
import { Save, Lock, User as UserIcon } from 'lucide-react'
import { authApi } from '../api/authApi'
import { Button } from '../components/ui/Button'
import { Toast } from '../components/ui/Toast'
import { useAuthStore } from '../store/authStore'
import { User } from '../types'

interface ProfileForm {
  first_name: string
  last_name: string
  email: string
  phone: string
  address: string
}

interface PasswordForm {
  password: string
  confirm_password: string
}

type ProfileUser = User & {
  first_name?: string
  last_name?: string
}

export const ProfilePage: React.FC = () => {
  const { user, setUser } = useAuthStore()
  const profileUser = user as ProfileUser | null
  const [toast, setToast] = useState<{ message: string; type: 'success' | 'error' } | null>(null)
  const [tab, setTab] = useState<'info' | 'password'>('info')

  const profileForm = useForm<ProfileForm>({
    defaultValues: {
      first_name: profileUser?.first_name || '',
      last_name: profileUser?.last_name || '',
      email: profileUser?.email || '',
      phone: profileUser?.phone || '',
      address: profileUser?.address || '',
    },
  })

  const passwordForm = useForm<PasswordForm>()

  const handleSaveProfile = async (data: ProfileForm) => {
    if (!profileUser) return
    try {
      const res = await authApi.updateProfile(profileUser.id, data)
      setUser(res.data)
      setToast({ message: 'Cập nhật thông tin thành công!', type: 'success' })
    } catch {
      setToast({ message: 'Cập nhật thất bại. Vui lòng thử lại.', type: 'error' })
    }
  }

  const handleChangePassword = async (data: PasswordForm) => {
    if (!profileUser) return
    if (data.password !== data.confirm_password) {
      setToast({ message: 'Mật khẩu xác nhận không khớp.', type: 'error' })
      return
    }
    try {
      await authApi.updateProfile(profileUser.id, { password: data.password })
      setToast({ message: 'Đổi mật khẩu thành công!', type: 'success' })
      passwordForm.reset()
    } catch {
      setToast({ message: 'Đổi mật khẩu thất bại.', type: 'error' })
    }
  }

  if (!profileUser) return null

  return (
    <div className="mx-auto max-w-2xl px-4 py-8">
      <h1 className="mb-6 flex items-center gap-3 text-3xl font-bold text-gray-900">
        <UserIcon size={30} className="text-slate-700" />
        Tài khoản của tôi
      </h1>

      {/* Tabs */}
      <div className="mb-6 flex gap-1 rounded-xl bg-gray-100 p-1">
        <button
          onClick={() => setTab('info')}
          className={`flex-1 rounded-lg py-2 text-sm font-medium transition-colors ${tab === 'info' ? 'bg-white shadow text-gray-900' : 'text-gray-500 hover:text-gray-700'}`}
        >
          Thông tin cá nhân
        </button>
        <button
          onClick={() => setTab('password')}
          className={`flex-1 rounded-lg py-2 text-sm font-medium transition-colors ${tab === 'password' ? 'bg-white shadow text-gray-900' : 'text-gray-500 hover:text-gray-700'}`}
        >
          Đổi mật khẩu
        </button>
      </div>

      {tab === 'info' && (
        <div className="rounded-2xl bg-white p-6 shadow-sm">
          {/* Read-only info */}
          <div className="mb-6 rounded-xl bg-gray-50 p-4">
            <p className="text-sm text-gray-500">Tên đăng nhập</p>
            <p className="font-semibold text-gray-900">{profileUser.username}</p>
            <p className="mt-2 text-sm text-gray-500">Vai trò</p>
            <span className={`inline-block rounded-full px-3 py-0.5 text-xs font-medium ${
              profileUser.role === 'admin' ? 'bg-red-100 text-red-700' :
              profileUser.role === 'staff' ? 'bg-yellow-100 text-yellow-700' :
              'bg-green-100 text-green-700'
            }`}>{profileUser.role}</span>
          </div>

          <form onSubmit={profileForm.handleSubmit(handleSaveProfile)} className="space-y-4">
            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <label className="mb-1 block text-sm font-medium text-gray-700">Họ</label>
                <input
                  {...profileForm.register('last_name')}
                  className="w-full rounded-xl border px-4 py-2.5 focus:border-transparent focus:outline-none focus:ring-2 focus:ring-slate-500"
                  placeholder="Nguyễn"
                />
              </div>
              <div>
                <label className="mb-1 block text-sm font-medium text-gray-700">Tên</label>
                <input
                  {...profileForm.register('first_name')}
                  className="w-full rounded-xl border px-4 py-2.5 focus:border-transparent focus:outline-none focus:ring-2 focus:ring-slate-500"
                  placeholder="Văn A"
                />
              </div>
            </div>
            <div>
              <label className="mb-1 block text-sm font-medium text-gray-700">Email</label>
              <input
                {...profileForm.register('email')}
                type="email"
                className="w-full rounded-xl border px-4 py-2.5 focus:border-transparent focus:outline-none focus:ring-2 focus:ring-slate-500"
              />
            </div>
            <div>
              <label className="mb-1 block text-sm font-medium text-gray-700">Số điện thoại</label>
              <input
                {...profileForm.register('phone')}
                type="tel"
                className="w-full rounded-xl border px-4 py-2.5 focus:border-transparent focus:outline-none focus:ring-2 focus:ring-slate-500"
                placeholder="0912345678"
              />
            </div>
            <div>
              <label className="mb-1 block text-sm font-medium text-gray-700">Địa chỉ</label>
              <textarea
                {...profileForm.register('address')}
                rows={3}
                className="w-full rounded-xl border px-4 py-2.5 focus:border-transparent focus:outline-none focus:ring-2 focus:ring-slate-500"
                placeholder="123 Đường ABC, Quận 1, TP.HCM"
              />
            </div>
            <Button type="submit" loading={profileForm.formState.isSubmitting} className="w-full">
              <Save size={16} className="mr-2" /> Lưu thông tin
            </Button>
          </form>
        </div>
      )}

      {tab === 'password' && (
        <div className="rounded-2xl bg-white p-6 shadow-sm">
          <form onSubmit={passwordForm.handleSubmit(handleChangePassword)} className="space-y-4">
            <div>
              <label className="mb-1 block text-sm font-medium text-gray-700">Mật khẩu mới</label>
              <input
                {...passwordForm.register('password', { required: true, minLength: 8 })}
                type="password"
                className="w-full rounded-xl border px-4 py-2.5 focus:border-transparent focus:outline-none focus:ring-2 focus:ring-slate-500"
                placeholder="Tối thiểu 8 ký tự"
              />
              {passwordForm.formState.errors.password && (
                <p className="mt-1 text-xs text-red-600">Mật khẩu tối thiểu 8 ký tự</p>
              )}
            </div>
            <div>
              <label className="mb-1 block text-sm font-medium text-gray-700">Xác nhận mật khẩu mới</label>
              <input
                {...passwordForm.register('confirm_password', { required: true })}
                type="password"
                className="w-full rounded-xl border px-4 py-2.5 focus:border-transparent focus:outline-none focus:ring-2 focus:ring-slate-500"
                placeholder="Nhập lại mật khẩu"
              />
            </div>
            <Button type="submit" loading={passwordForm.formState.isSubmitting} className="w-full">
              <Lock size={16} className="mr-2" /> Đổi mật khẩu
            </Button>
          </form>
        </div>
      )}

      {toast && <Toast message={toast.message} type={toast.type} onClose={() => setToast(null)} />}
    </div>
  )
}

