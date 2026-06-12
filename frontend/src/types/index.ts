export interface User {
  id: number
  username: string
  email: string
  role: 'admin' | 'staff' | 'customer'
  first_name?: string
  last_name?: string
  phone?: string
  address?: string
  avatar_url?: string
  is_active?: boolean
  created_at?: string
}

export interface AuthTokens {
  access: string
  refresh: string
}

export interface Category {
  id: number
  name: string
  slug: string
  description?: string
  icon_url?: string
}

export interface Product {
  id: number
  name: string
  slug: string
  price: number
  original_price?: number
  stock: number
  category: Category
  description: string
  image_url: string
  rating: number
  review_count: number
  is_active: boolean
  is_wishlisted?: boolean
  reviews?: Review[]
  book?: BookDetail
  electronics?: ElectronicsDetail
  fashion?: FashionDetail
  food?: FoodDetail
  sports?: SportsDetail
  toys?: ToysDetail
  home_appliance?: HomeApplianceDetail
  beauty?: BeautyDetail
  stationery?: StationeryDetail
  automotive?: AutomotiveDetail
}

export interface BookDetail {
  author: string
  publisher: string
  isbn: string
  pages: number
  language: string
  genre: string
}

export interface ElectronicsDetail {
  brand: string
  model_number: string
  warranty_months: number
  specs: Record<string, string>
  color_options: string[]
}

export interface FashionDetail {
  brand: string
  sizes: string[]
  colors: string[]
  material: string
  gender: string
  season: string
}

export interface FoodDetail {
  weight_g: number
  expiry_days: number
  ingredients: string
  is_organic: boolean
  origin: string
}

export interface SportsDetail {
  brand: string
  sport_type: string
  material: string
  suitable_age: string
}

export interface ToysDetail {
  brand: string
  age_min: number
  age_max: number
  material: string
  num_pieces: number
}

export interface HomeApplianceDetail {
  brand: string
  power_watt: number
  warranty_months: number
  energy_rating: string
}

export interface BeautyDetail {
  brand: string
  skin_type: string
  volume_ml: number
  origin: string
  expiry_months: number
}

export interface StationeryDetail {
  brand: string
  pack_quantity: number
  material: string
  color: string
}

export interface AutomotiveDetail {
  brand: string
  compatibility: string
  material: string
  warranty_months: number
}

export interface CartItem {
  id: number
  product_id: number
  product_name: string
  product_image: string
  quantity: number
  unit_price: number
  subtotal: number
}

export interface Cart {
  id: number
  user_id: number
  items: CartItem[]
  total_price: number
  total_items: number
}

export interface OrderItem {
  id: number
  product_id: number
  product_name: string
  product_image: string
  quantity: number
  unit_price: number
  subtotal: number
}

export interface Order {
  id: number
  user_id: number
  total_price: number
  status: 'pending' | 'confirmed' | 'paid' | 'shipping' | 'delivered' | 'cancelled'
  shipping_address: string
  shipping_name: string
  shipping_phone: string
  note: string
  items: OrderItem[]
  created_at: string
  updated_at: string
}

export interface TrackingEntry {
  id: number
  status: string
  location: string
  note: string
  timestamp: string
}

export interface Shipment {
  id: number
  order_id: number
  tracking_code: string
  carrier: string
  status: string
  estimated_days: number
  tracking_history: TrackingEntry[]
}

export interface Recommendation {
  product_id: number
  id?: number
  score?: number
  name: string
  price: string | number
  category?: string
  image_url: string
  interaction_count?: number
}

export interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
  products?: Array<{ id: number; name: string; price: string | number; image_url: string; category: string }>
}

export interface PaginatedResponse<T> {
  count: number
  next: string | null
  previous: string | null
  results: T[]
}

export interface Review {
  id: number
  product: number
  user_id: number
  user_name: string
  rating: number
  comment: string
  created_at: string
}
