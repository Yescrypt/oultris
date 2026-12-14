import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { Search } from 'lucide-react'
import CatalogCard from '../components/common/CatalogCard'
import { SkeletonCard } from '../components/common/Loader'
import { itemsFrom, projectsAPI } from '../api'

export default function CatalogPage() {
  const [params, setParams] = useSearchParams()
  const search = params.get('search') ?? ''
  const category = params.get('category__slug') ?? ''
  const page = Math.max(1, Number.parseInt(params.get('page'), 10) || 1)
  const [categories, setCategories] = useState([])
  const [result, setResult] = useState({ items: [], next: false, loading: true })

  useEffect(() => {
    const controller = new AbortController()
    projectsAPI.getCategories(controller.signal).then(({ data }) => setCategories(itemsFrom(data))).catch(() => {})
    return () => controller.abort()
  }, [])

  useEffect(() => {
    const controller = new AbortController()
    setResult({ items: [], next: false, loading: true })
    projectsAPI.getList({ search, category__slug: category, page }, controller.signal)
      .then(({ data }) => setResult({ items: itemsFrom(data), next: Boolean(data.next), loading: false }))
      .catch(() => {
        if (!controller.signal.aborted) setResult({ items: [], next: false, loading: false, failed: true })
      })
    return () => controller.abort()
  }, [search, category, page])

  function changeParam(name, value) {
    const next = new URLSearchParams(params)
    if (name !== 'page') next.delete('page')
    if (value) next.set(name, value)
    else next.delete(name)
    setParams(next, { replace: name === 'search' })
  }

  return (
    <section className="mx-auto max-w-7xl px-4 py-12 font-sans sm:px-6 lg:px-8">
      <header className="oultris-catalog-intro">
        <h1 className="text-4xl font-bold tracking-tight text-cream sm:text-5xl">Loyihalar</h1>
        <p className="mt-3 text-gray-300">Kiberxavfsizlik va dasturlash bo‘yicha ishlab chiqqan loyihalarim.</p>
        <div className="oultris-catalog-filters my-8 flex flex-wrap gap-3">
          <label className="relative block w-full sm:max-w-xs">
            <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" aria-hidden="true" />
            <input value={search} type="search" aria-label="Qidirish" placeholder="Qidirish…"
              onChange={e => changeParam('search', e.target.value)}
              className="w-full rounded-lg border border-white/15 bg-dark py-2.5 pl-10 pr-3 text-sm text-cream" />
          </label>
          <select value={category} aria-label="Kategoriya" onChange={e => changeParam('category__slug', e.target.value)}
            className="rounded-lg border border-white/15 bg-dark px-3 py-2.5 text-sm text-cream">
            <option value="">Barcha kategoriyalar</option>
            {categories.map(item => <option key={item.id} value={item.slug}>{item.name}</option>)}
          </select>
        </div>
      </header>
      {result.loading ? (
        <div role="status" aria-label="Yuklanmoqda" className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {[1, 2, 3].map(i => <SkeletonCard key={i} />)}
        </div>
      ) : result.items.length ? (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {result.items.map(item => <CatalogCard key={item.id} item={item} />)}
        </div>
      ) : (
        <p className="rounded-2xl border border-white/10 bg-dark p-8 text-gray-300">
          {result.failed ? 'Ma’lumotni yuklab bo‘lmadi.' : 'Loyiha topilmadi.'}
        </p>
      )}
      {(page > 1 || result.next) && (
        <nav aria-label="Sahifalash" className="mt-8 flex items-center gap-4">
          {page > 1 && <button type="button" className="btn-outline" onClick={() => changeParam('page', page - 1)}>Oldingi</button>}
          <span className="text-sm text-gray-400">{page}-sahifa</span>
          {result.next && <button type="button" className="btn-outline" onClick={() => changeParam('page', page + 1)}>Keyingi</button>}
        </nav>
      )}
    </section>
  )
}
