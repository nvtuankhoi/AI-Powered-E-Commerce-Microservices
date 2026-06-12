import React, { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Bot, Sparkles } from 'lucide-react'
import { aiApi } from '../../api/aiApi'
import { Recommendation } from '../../types'
import { ProductCard } from '../products/ProductCard'
import { Spinner } from '../ui/Spinner'

export const SimilarProducts: React.FC<{ productId: number }> = ({ productId }) => {
  const [similar, setSimilar] = useState<Recommendation[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let isMounted = true

    aiApi
      .getSimilar(productId)
      .then((response) => {
        if (isMounted) setSimilar(response.data)
      })
      .catch(() => {
        if (isMounted) setSimilar([])
      })
      .finally(() => {
        if (isMounted) setLoading(false)
      })

    return () => { isMounted = false }
  }, [productId])

  if (loading) return <div className="flex justify-center py-8"><Spinner size="sm" /></div>
  if (similar.length === 0) return null

  return (
    <section className="section" style={{ padding: 0, marginTop: '60px' }}>
      <div className="section-header">
        <div>
          <h2 className="section-title">
            <Bot size={22} style={{ verticalAlign: 'middle' }} /> Sản phẩm tương tự
            <span className="ai-chip"><Sparkles size={11} /> AI Powered</span>
          </h2>
          <p className="section-sub">Các sản phẩm được AI đánh giá là tương đồng dựa trên đặc trưng nội dung.</p>
        </div>
        <Link to="/products" className="see-all">Xem thêm →</Link>
      </div>
      <div className="product-grid" style={{ gridTemplateColumns: 'repeat(5, 1fr)' }}>
        {similar.slice(0, 5).map((item) => (
          <ProductCard key={item.product_id} product={item} />
        ))}
      </div>
    </section>
  )
}
