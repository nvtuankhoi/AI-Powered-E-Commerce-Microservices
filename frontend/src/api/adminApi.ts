import api from './axios'
import { Order, Product, User } from '../types'

export interface AdminStats {
  total_users: number
  total_products: number
  total_orders: number
  total_revenue: number
}

export const adminApi = {
  // Users
  getUsers: (params?: { page?: number; search?: string }) =>
    api.get<User[]>('/users/', { params }),
  updateUser: (id: number, data: Partial<User>) =>
    api.patch<User>(`/users/${id}/`, data),

  // Products
  getProducts: (params?: { page?: number; search?: string; category?: string }) =>
    api.get<{ count: number; next: string | null; previous: string | null; results: Product[] }>('/products/', { params }),
  createProduct: (data: Partial<Product> & { category_id?: number }) =>
    api.post<Product>('/products/', data),
  updateProduct: (id: number, data: Partial<Product> & { category_id?: number }) =>
    api.patch<Product>(`/products/${id}/`, data),
  deleteProduct: (id: number) =>
    api.delete(`/products/${id}/`),

  // Orders
  getOrders: (params?: { page?: number; status?: string }) =>
    api.get<{ count: number; next: string | null; previous: string | null; results: Order[] }>('/orders/', { params }),
  updateOrderStatus: (id: number, status: string) =>
    api.patch(`/orders/${id}/status/`, { status }),

  // Shipments
  getShipments: () => api.get('/shipping/'),
  updateShipmentStatus: (id: number, data: { status: string; location?: string; note?: string }) =>
    api.put(`/shipping/${id}/update/`, data),

  // Stats from interaction service  
  getTopProducts: (limit = 10) =>
    api.get<Array<{ product_id: number; total_score: number; name?: string }>>(`/interactions/top-products/?limit=${limit}`),

  // Thống kê đơn hàng theo trạng thái — dùng cho dashboard chart
  getOrderStats: () =>
    api.get<Array<{ status: string; count: number; total_revenue: number }>>('/orders/stats/'),
}
