import { create } from 'zustand'
import { cartApi } from '../api/cartApi'
import { Cart } from '../types'

interface CartState {
  cart: Cart | null
  cartCount: number
  loading: boolean
  fetchCart: () => Promise<void>
  fetchCount: () => Promise<void>
  clearLocalCart: () => void
}

export const useCartStore = create<CartState>((set) => ({
  cart: null,
  cartCount: 0,
  loading: false,
  fetchCart: async () => {
    set({ loading: true })
    try {
      const response = await cartApi.getCart()
      set({ cart: response.data, cartCount: response.data.total_items })
    } catch {
      set({ cart: null })
    } finally {
      set({ loading: false })
    }
  },
  fetchCount: async () => {
    try {
      const response = await cartApi.getCount()
      set({ cartCount: response.data.count })
    } catch {
      set({ cartCount: 0 })
    }
  },
  clearLocalCart: () => set({ cart: null, cartCount: 0 }),
}))
