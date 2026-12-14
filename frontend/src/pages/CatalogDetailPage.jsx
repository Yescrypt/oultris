import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { ArrowLeft, ArrowUpRight } from 'lucide-react'
import CatalogCard from '../components/common/CatalogCard'
import Loader from '../components/common/Loader'
import RichText from '../components/common/RichText'
import { projectBanner } from '../content/projectCovers'
import { itemsFrom, projectsAPI } from '../api'

export default function CatalogDetailPage() {
  const { slug } = useParams()
  const [item, setItem] = useState(null)
  const [related, setRelated] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const controller = new AbortController()
    setItem(null)
    setRelated([])
    setLoading(true)
    projectsAPI.getDetail(slug, controller.signal)
      .then(({ data }) => setItem(data))
      .catch(() => {})
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false)
      })
    projectsAPI.getList({}, controller.signal)
      .then(({ data }) => setRelated(itemsFrom(data).filter(entry => entry.slug !== slug).slice(0, 3)))
      .catch(() => {})
    return () => controller.abort()
  }, [slug])

  if (loading) return <Loader />

  const banner = item ? projectBanner(item) : null
  const image = banner ?? item?.image

  return (
    <div className="oultris-detail-page mx-auto max-w-7xl px-4 py-12 font-sans sm:px-6 lg:px-8">
      <Link to="/projects" className="inline-flex items-center gap-2 text-sm text-gray-300 hover:text-cream">
        <ArrowLeft size={16} aria-hidden="true" /> Loyihalar
      </Link>
      {!item ? <h1 className="mt-6 text-3xl font-bold text-cream">Loyiha topilmadi.</h1> : (
        <article className="mt-6 max-w-4xl">
          <header className="oultris-detail-heading">
            {item.category && <p className="mb-2 text-sm font-medium text-emerald-300">{item.category.name}</p>}
            <h1 className="text-4xl font-bold tracking-tight text-cream sm:text-5xl">{item.title}</h1>
            <p className="mt-4 max-w-3xl text-lg leading-relaxed text-gray-300">{item.short_description}</p>
            {(item.github_url || item.demo_url) && (
              <div className="mt-6 flex flex-wrap gap-3">
                {item.github_url && <a href={item.github_url} className="btn-outline">GitHub <ArrowUpRight size={15} aria-hidden="true" /></a>}
                {item.demo_url && <a href={item.demo_url} className="btn-primary">Loyiha sahifasi <ArrowUpRight size={15} aria-hidden="true" /></a>}
              </div>
            )}
          </header>
          {image && <img src={image} alt={`${item.title} muqovasi`} decoding="async"
            className={`mt-8 max-h-96 w-full rounded-2xl border border-white/10 ${banner ? 'bg-[#0b101b] object-contain' : 'object-cover'}`} />}
          {item.description && <RichText className="article-content mt-9" html={item.description} />}
          {item.install_command && (
            <section className="mt-9">
              <h2 className="mb-3 text-xl font-semibold text-cream">O‘rnatish</h2>
              <pre className="code-block"><code>{item.install_command}</code></pre>
            </section>
          )}
          {item.usage && (
            <section className="mt-9">
              <h2 className="mb-3 text-xl font-semibold text-cream">Foydalanish</h2>
              <RichText className="article-content" html={item.usage} />
            </section>
          )}
        </article>
      )}
      {item && related.length > 0 && (
        <section className="mt-12 border-t border-white/10 pt-8">
          <h2 className="mb-4 text-xl font-semibold text-cream">Boshqa loyihalar</h2>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {related.map(entry => <CatalogCard key={entry.id} item={entry} />)}
          </div>
        </section>
      )}
    </div>
  )
}
