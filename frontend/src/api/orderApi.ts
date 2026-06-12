import api from './axios'
import { Order, PaginatedResponse, Shipment } from '../types'

interface CreateOrderData {
  shipping_address: string
  shipping_name: string
  shipping_phone: string
  payment_method: string
  note?: string
}

export const orderApi = {
  createOrder: (data: CreateOrderData) =>
    api.post<{ order: Order; transaction_id: string; tracking_code: string }>('/orders/create/', data),

  getOrders: () => api.get<PaginatedResponse<Order>>('/orders/'),

  getOrder: (id: number) => api.get<Order>(`/orders/${id}/`),

  cancelOrder: (id: number) => api.post(`/orders/${id}/cancel/`),

  getShipmentStatus: (orderId: number) => api.get<Shipment>(`/shipping/status/${orderId}/`),
}
