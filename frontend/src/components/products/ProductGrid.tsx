import React from 'react'
import { Product } from '../../types'
import { SkeletonGrid } from '../ui/SkeletonCard'
import { ProductCard } from './ProductCard'

interface ProductGridProps {
  products: Product[]
  loading?: boolean
  onAddToCart?: (productId: number) => void
}

export const ProductGrid: React.FC<ProductGridProps> = ({ products, loading = false, onAddToCart }) => {
  // Dùng skeleton thay spinner để UX mượt hơn
  if (loading) {
    return <SkeletonGrid count={10} />
  }

  if (products.length === 0) {
    return (
      <div className="py-12 text-center text-gray-500">
        <p className="mb-3 text-4xl">🔍</p>
        <p>Không tìm thấy sản phẩm nào</p>
      </div>
    )
  }

  return (
    <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5">
      {products.map((product) => (
        <ProductCard key={product.id} product={product} onAddToCart={onAddToCart} />
      ))}
    </div>
  )
}
