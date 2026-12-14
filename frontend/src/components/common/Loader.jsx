export default function Loader() {
  return (
    <div role="status" className="grid min-h-screen place-items-center bg-darker text-sm text-gray-300">
      Sahifa yuklanmoqda…
    </div>
  )
}

export function Spinner({ size = 'sm', className = '' }) {
  const sizes = { sm: 'w-4 h-4', md: 'w-6 h-6', lg: 'w-8 h-8' }
  return (
    <div className={`${sizes[size]} ${className}`}>
      <div className="w-full h-full rounded-full border-2 border-primary/20
                      border-t-primary animate-spin" />
    </div>
  )
}

// Skeleton karta
export function SkeletonCard() {
  return (
    <div className="card p-4 space-y-3 animate-pulse">
      <div className="skeleton h-40 rounded-lg" />
      <div className="skeleton h-4 w-3/4 rounded" />
      <div className="skeleton h-3 w-full rounded" />
      <div className="skeleton h-3 w-2/3 rounded" />
    </div>
  )
}