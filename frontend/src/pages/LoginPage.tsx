import React, { useState } from 'react'
import { isAxiosError } from 'axios'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { z } from 'zod'
import { zodResolver } from '@hookform/resolvers/zod'
import { authApi } from '../api/authApi'
import { Button } from '../components/ui/Button'
import { Toast } from '../components/ui/Toast'
import { useAuthStore } from '../store/authStore'
import { useCartStore } from '../store/cartStore'

const loginSchema = z.object({
  username: z.string().min(1, 'Vui lòng nhập tên đăng nhập'),
  password: z.string().min(1, 'Vui lòng nhập mật khẩu'),
})

type LoginFormValues = z.infer<typeof loginSchema>

const getErrorMessage = (error: unknown, fallback: string) => {
  if (isAxiosError(error)) {
    const data = error.response?.data
    if (typeof data === 'string') {
      return data
    }
    if (data && typeof data === 'object') {
      if ('detail' in data && typeof data.detail === 'string') {
        return data.detail
      }
      const firstValue = Object.values(data)[0]
      if (Array.isArray(firstValue) && firstValue.length > 0) {
        return String(firstValue[0])
      }
      if (typeof firstValue === 'string') {
        return firstValue
      }
    }
  }

  return fallback
}

const inputClassName =
  'w-full rounded-xl border border-gray-300 px-4 py-3 focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/30'

export const LoginPage: React.FC = () => {
  const navigate = useNavigate()
  const { isLoggedIn, login, setUser } = useAuthStore()
  const fetchCount = useCartStore((state) => state.fetchCount)
  const [submitting, setSubmitting] = useState(false)
  const [toast, setToast] = useState<{ message: string; type: 'success' | 'error' } | null>(null)

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<LoginFormValues>({
    resolver: zodResolver(loginSchema),
    defaultValues: {
      username: '',
      password: '',
    },
  })

  const onSubmit = async (values: LoginFormValues) => {
    setSubmitting(true)
    try {
      const response = await authApi.login(values)
      login(response.data.user, response.data.access, response.data.refresh)

      try {
        const me = await authApi.getMe()
        setUser(me.data)
      } catch {
        // Login response already contains usable user data.
      }

      await fetchCount()
      navigate('/', { replace: true })
    } catch (error) {
      setToast({
        message: getErrorMessage(error, 'Đăng nhập thất bại. Vui lòng thử lại.'),
        type: 'error',
      })
    } finally {
      setSubmitting(false)
    }
  }

  if (isLoggedIn) {
    return <Navigate to="/" replace />
  }

  return (
    <div className="flex min-h-[calc(100vh-8rem)] items-center justify-center px-4 py-10">
      <div className="w-full max-w-md rounded-2xl bg-white p-8 shadow-lg">
        <div className="mb-8 text-center">
          <h1 className="text-3xl font-bold text-gray-900">Đăng nhập</h1>
          <p className="mt-2 text-sm text-gray-500">Truy cập tài khoản ShopAI để tiếp tục mua sắm.</p>
        </div>

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-5">
          <div>
            <label htmlFor="username" className="mb-2 block text-sm font-medium text-gray-700">
              Tên đăng nhập
            </label>
            <input id="username" type="text" className={inputClassName} {...register('username')} />
            {errors.username && <p className="mt-1 text-sm text-red-600">{errors.username.message}</p>}
          </div>

          <div>
            <label htmlFor="password" className="mb-2 block text-sm font-medium text-gray-700">
              Mật khẩu
            </label>
            <input id="password" type="password" className={inputClassName} {...register('password')} />
            {errors.password && <p className="mt-1 text-sm text-red-600">{errors.password.message}</p>}
          </div>

          <Button type="submit" loading={submitting} className="w-full justify-center">
            Đăng nhập
          </Button>
        </form>

        <p className="mt-6 text-center text-sm text-gray-600">
          Chưa có tài khoản?{' '}
          <Link to="/register" className="font-semibold text-primary-600 hover:text-primary-700">
            Đăng ký ngay
          </Link>
        </p>
      </div>

      {toast && <Toast message={toast.message} type={toast.type} onClose={() => setToast(null)} />}
    </div>
  )
}
