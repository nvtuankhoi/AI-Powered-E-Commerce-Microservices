import React, { useEffect, useState } from 'react'
import { Sparkles } from 'lucide-react'
import { aiApi } from '../../api/aiApi'
import { cartApi } from '../../api/cartApi'
import { Recommendation } from '../../types'
import { useCartStore } from '../../store/cartStore'
import { ProductCard } from '../products/ProductCard'
import { Spinner } from '../ui/Spinner'

interface Props {
  userId: number
}

export const RecommendationSection: React.FC<Props> = ({ userId }) => {
  const [recommendations, setRecommendations] = useState<Recommendation[]>([])
  const [loading, setLoading] = useState(true)
  const { fetchCount } = useCartStore()

  useEffect(() => {
    let isMounted = true

    aiApi
      .getRecommendations(userId, 8)
      .then((response) => {
        if (isMounted) {
          setRecommendations(response.data.recommendations)
        }
      })
      .catch(() => {
        if (isMounted) {
          setRecommendations([])
        }
      })
      .finally(() => {
        if (isMounted) {
          setLoading(false)
        }
      })

    return () => {
      isMounted = false
    }
  }, [userId])

  const addToCart = async (productId: number) => {
    try {
      await cartApi.addToCart(productId, 1)
      await fetchCount()
    } catch {
      // Ignore quick-add failures in recommendation rail.
    }
  }

  if (loading) {
    return (
      <div className="flex justify-center py-8">
        <Spinner />
      </div>
    )
  }

  if (recommendations.length === 0) {
    return null
  }

  return (
    <section className="py-8">
      <h2 className="mb-4 flex items-center gap-2 text-xl font-bold text-gray-800">
        <Sparkles className="text-blue-600" size={22} />
        Gợi ý cho bạn
      </h2>
      <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
        {recommendations.map((recommendation) => (
          <ProductCard key={recommendation.product_id} product={recommendation} onAddToCart={addToCart} />
        ))}
      </div>
    </section>
  )
}
