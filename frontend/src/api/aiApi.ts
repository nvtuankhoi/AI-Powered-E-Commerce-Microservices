import api from './axios'
import { ChatMessage, Recommendation } from '../types'

interface RecommendResponse {
  user_id: number
  recommendations: Recommendation[]
  sources: { lstm: number[]; gnn: number[]; graph: number[] }
}

interface ChatRequest {
  query: string
  user_id: number
  session_id: string
  chat_history: ChatMessage[]
}

interface ChatResponse {
  response: string
  products: Array<{ id: number; name: string; price: number; image_url: string; category: string }>
  session_id: string
}

export const aiApi = {
  getRecommendations: (user_id: number, top_k = 8, query?: string) =>
    api.get<RecommendResponse>('/ai/recommend', { params: { user_id, top_k, query } }),

  getTrending: () => api.get<Recommendation[]>('/ai/recommend/trending'),

  getSimilar: (product_id: number) => api.get<Recommendation[]>(`/ai/recommend/similar/${product_id}`),

  chat: (data: ChatRequest) => api.post<ChatResponse>('/ai/chatbot', data),

  logInteraction: (data: {
    user_id: number
    product_id?: number
    action: string
    session_id: string
    query?: string
    metadata?: Record<string, unknown>
  }) => api.post('/interactions/', data),
}
