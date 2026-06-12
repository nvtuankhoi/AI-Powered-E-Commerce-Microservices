import React from 'react'

/**
 * SkeletonCard — Placeholder card với animation shimmer.
 * Dùng thay Spinner khi load danh sách sản phẩm để UX mượt hơn.
 */
export const SkeletonCard: React.FC = () => (
  <div className="product-card skeleton-card" aria-hidden="true">
    {/* Image placeholder */}
    <div className="skeleton-img shimmer" />

    {/* Body */}
    <div className="skeleton-body">
      <div className="skeleton-line short shimmer" />
      <div className="skeleton-line long shimmer" />
      <div className="skeleton-line medium shimmer" />

      {/* Stars */}
      <div className="skeleton-stars shimmer" />

      {/* Price */}
      <div style={{ display: 'flex', gap: '8px', alignItems: 'center', marginTop: '10px' }}>
        <div className="skeleton-price shimmer" />
        <div className="skeleton-price-old shimmer" />
      </div>

      {/* Button */}
      <div className="skeleton-btn shimmer" />
    </div>

    <style>{`
      .skeleton-card {
        pointer-events: none;
        overflow: hidden;
      }
      .skeleton-img {
        width: 100%;
        aspect-ratio: 1 / 1;
        border-radius: 12px;
        background: var(--surface-3, #E5E7EB);
      }
      .skeleton-body {
        padding: 12px 4px 4px;
        display: flex;
        flex-direction: column;
        gap: 8px;
      }
      .skeleton-line {
        height: 12px;
        border-radius: 6px;
        background: var(--surface-3, #E5E7EB);
      }
      .skeleton-line.short  { width: 45%; }
      .skeleton-line.medium { width: 70%; }
      .skeleton-line.long   { width: 90%; }
      .skeleton-stars {
        height: 10px;
        width: 80px;
        border-radius: 6px;
        background: var(--surface-3, #E5E7EB);
      }
      .skeleton-price {
        height: 18px;
        width: 70px;
        border-radius: 6px;
        background: var(--surface-3, #E5E7EB);
      }
      .skeleton-price-old {
        height: 12px;
        width: 50px;
        border-radius: 6px;
        background: var(--surface-3, #E5E7EB);
      }
      .skeleton-btn {
        height: 34px;
        border-radius: 10px;
        background: var(--surface-3, #E5E7EB);
        margin-top: 4px;
      }
      @keyframes shimmer {
        0%   { opacity: 0.6; }
        50%  { opacity: 1;   }
        100% { opacity: 0.6; }
      }
      .shimmer {
        animation: shimmer 1.4s ease-in-out infinite;
      }
    `}</style>
  </div>
)

/**
 * SkeletonGrid — Lưới skeleton, thay thế Spinner trong ProductGrid.
 */
export const SkeletonGrid: React.FC<{ count?: number }> = ({ count = 10 }) => (
  <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5">
    {Array.from({ length: count }).map((_, i) => (
      <SkeletonCard key={i} />
    ))}
  </div>
)
