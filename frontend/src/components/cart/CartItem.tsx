import React from 'react'
import { Minus, Plus, Trash2 } from 'lucide-react'
import { CartItem as CartItemType } from '../../types'

interface Props {
  item: CartItemType
  onUpdate: (itemId: number, quantity: number) => void
  onRemove: (itemId: number) => void
}

export const CartItemComponent: React.FC<Props> = ({ item, onUpdate, onRemove }) => (
  <div className="flex items-center gap-4 border-b border-gray-100 py-4">
    <img
      src={item.product_image || 'https://via.placeholder.com/80'}
      alt={item.product_name}
      className="h-20 w-20 flex-shrink-0 rounded-lg object-cover"
    />
    <div className="min-w-0 flex-1">
      <p className="line-clamp-2 font-medium text-gray-800">{item.product_name}</p>
      <p className="mt-1 font-bold text-blue-600">{Number(item.unit_price).toLocaleString('vi-VN')}đ</p>
    </div>
    <div className="flex items-center gap-2">
      <button
        onClick={() => onUpdate(item.id, item.quantity - 1)}
        className="rounded-full p-1 transition-colors hover:bg-gray-100"
        type="button"
      >
        <Minus size={16} />
      </button>
      <span className="w-8 text-center font-medium">{item.quantity}</span>
      <button
        onClick={() => onUpdate(item.id, item.quantity + 1)}
        className="rounded-full p-1 transition-colors hover:bg-gray-100"
        type="button"
      >
        <Plus size={16} />
      </button>
    </div>
    <p className="w-24 text-right font-semibold text-gray-700">{Number(item.subtotal).toLocaleString('vi-VN')}đ</p>
    <button
      onClick={() => onRemove(item.id)}
      className="ml-2 text-red-500 transition-colors hover:text-red-700"
      type="button"
    >
      <Trash2 size={18} />
    </button>
  </div>
)
