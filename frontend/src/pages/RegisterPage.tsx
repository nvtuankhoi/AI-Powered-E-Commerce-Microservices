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

const registerSchema = z
  .object({
    username: z.string().min(3, 'Tên đăng nhập phải có ít nhất 3 ký tự'),
    email: z.string().email('Email không hợp lệ'),
    password: z.string().min(8, 'Mật khẩu phải có ít nhất 8 ký tự'),
    confirm_password: z.string().min(8, 'Vui lòng xác nhận mật khẩu'),
  })
  .refine((values) => values.password === values.confirm_password, {
    path: ['confirm_password'],
    message: 'Mật khẩu xác nhận không khớp',
  })

type RegisterFormValues = z.infer<typeof registerSchema>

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

export const RegisterPage: React.FC = () => {
  const navigate = useNavigate()
  const { isLoggedIn, login, setUser } = useAuthStore()
  const fetchCount = useCartStore((state) => state.fetchCount)
  const [submitting, setSubmitting] = useState(false)
  const [toast, setToast] = useState<{ message: string; type: 'success' | 'error' } | null>(null)

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<RegisterFormValues>({
    resolver: zodResolver(registerSchema),
    defaultValues: {
      username: '',
      email: '',
      password: '',
      confirm_password: '',
    },
  })

  const onSubmit = async (values: RegisterFormValues) => {
    setSubmitting(true)
    try {
      const response = await authApi.register({
        username: values.username,
        email: values.email,
        password: values.password,
      })

      login(response.data.user, response.data.access, response.data.refresh)

      try {
        const me = await authApi.getMe()
        setUser(me.data)
      } catch {
        // Fallback to registration response if profile endpoint is unavailable.
      }

      await fetchCount()
      navigate('/', { replace: true })
    } catch (error) {
      setToast({
        message: getErrorMessage(error, 'Đăng ký thất bại. Vui lòng thử lại.'),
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
          <h1 className="text-3xl font-bold text-gray-900">Tạo tài khoản</h1>
          <p className="mt-2 text-sm text-gray-500">Đăng ký để nhận gợi ý AI và quản lý đơn hàng dễ dàng hơn.</p>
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
            <label htmlFor="email" className="mb-2 block text-sm font-medium text-gray-700">
              Email
            </label>
            <input id="email" type="email" className={inputClassName} {...register('email')} />
            {errors.email && <p className="mt-1 text-sm text-red-600">{errors.email.message}</p>}
          </div>

          <div>
            <label htmlFor="password" className="mb-2 block text-sm font-medium text-gray-700">
              Mật khẩu
            </label>
            <input id="password" type="password" className={inputClassName} {...register('password')} />
            {errors.password && <p className="mt-1 text-sm text-red-600">{errors.password.message}</p>}
          </div>

          <div>
            <label htmlFor="confirm_password" className="mb-2 block text-sm font-medium text-gray-700">
              Xác nhận mật khẩu
            </label>
            <input id="confirm_password" type="password" className={inputClassName} {...register('confirm_password')} />
            {errors.confirm_password && (
              <p className="mt-1 text-sm text-red-600">{errors.confirm_password.message}</p>
            )}
          </div>

          <Button type="submit" loading={submitting} className="w-full justify-center">
            Đăng ký
          </Button>
        </form>

        <p className="mt-6 text-center text-sm text-gray-600">
          Đã có tài khoản?{' '}
          <Link to="/login" className="font-semibold text-primary-600 hover:text-primary-700">
            Đăng nhập
          </Link>
        </p>
      </div>

      {toast && <Toast message={toast.message} type={toast.type} onClose={() => setToast(null)} />}
    </div>
  )
}
