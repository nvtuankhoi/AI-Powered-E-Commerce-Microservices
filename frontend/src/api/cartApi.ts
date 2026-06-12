import api from './axios'
import { Cart } from '../types'

export const cartApi = {
  getCart: () => api.get<Cart>('/cart/'),

  addToCart: (product_id: number, quantity = 1) => api.post<Cart>('/cart/add/', { product_id, quantity }),

  updateCart: (item_id: number, quantity: number) => api.put<Cart>('/cart/update/', { item_id, quantity }),

  removeItem: (item_id: number) => api.delete<Cart>(`/cart/remove/${item_id}/`),

  clearCart: () => api.delete('/cart/clear/'),

  getCount: () => api.get<{ count: number }>('/cart/count/'),
}
