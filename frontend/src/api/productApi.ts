import api from './axios'
import { Category, PaginatedResponse, Product, Review } from '../types'

interface ProductFilters {
  search?: string
  category?: string
  min_price?: number
  max_price?: number
  ordering?: string
  page?: number
}

export const productApi = {
  getProducts: (params?: ProductFilters) => api.get<PaginatedResponse<Product>>('/products/', { params }),

  getProduct: (id: number) => api.get<Product>(`/products/${id}/`),

  getSimilar: (id: number) => api.get<Product[]>(`/products/${id}/similar/`),

  getCategories: () => api.get<Category[] | PaginatedResponse<Category>>('/categories/'),

  getWishlist: () => api.get<Product[]>('/products/wishlist/'),

  toggleWishlist: (productId: number) => api.post<{ is_wishlisted: boolean }>('/products/wishlist/toggle/', { product_id: productId }),

  addReview: (productId: number, rating: number, comment: string) =>
    api.post<Review>(`/products/${productId}/reviews/`, { rating, comment }),
}
