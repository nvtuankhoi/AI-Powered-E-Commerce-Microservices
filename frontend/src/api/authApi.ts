import api from './axios'
import { AuthTokens, User } from '../types'

interface LoginResponse extends AuthTokens {
  user: User
}

interface RegisterResponse extends AuthTokens {
  user: User
}

export const authApi = {
  register: (data: { username: string; email: string; password: string }) => api.post<RegisterResponse>('/auth/register/', data),
  login: (data: { username: string; password: string }) => api.post<LoginResponse>('/auth/login/', data),
  logout: (refresh: string) => api.post('/auth/logout/', { refresh }),
  refreshToken: (refresh: string) => api.post<{ access: string }>('/auth/token/refresh/', { refresh }),
  getMe: () => api.get<User>('/users/me/'),
  updateProfile: (id: number, data: Partial<User> & { first_name?: string; last_name?: string; password?: string }) =>
    api.patch<User>(`/users/${id}/`, data),
}
