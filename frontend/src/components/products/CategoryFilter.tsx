import React from 'react'
import { Category } from '../../types'

interface CategoryFilterProps {
  categories: Category[]
  selected: string
  onSelect: (slug: string) => void
}

export const CategoryFilter: React.FC<CategoryFilterProps> = ({ categories, selected, onSelect }) => (
  <div className="scrollbar-hide flex gap-2 overflow-x-auto pb-2">
    <button
      onClick={() => onSelect('')}
      className={`flex-shrink-0 rounded-full px-4 py-2 text-sm font-medium transition-colors ${!selected ? 'bg-blue-600 text-white' : 'bg-gray-100 text-gray-700 hover:bg-gray-200'}`}
      type="button"
    >
      Tất cả
    </button>
    {categories.map((category) => (
      <button
        key={category.id}
        onClick={() => onSelect(category.slug)}
        className={`flex-shrink-0 rounded-full px-4 py-2 text-sm font-medium transition-colors ${selected === category.slug ? 'bg-blue-600 text-white' : 'bg-gray-100 text-gray-700 hover:bg-gray-200'}`}
        type="button"
      >
        {category.name}
      </button>
    ))}
  </div>
)
