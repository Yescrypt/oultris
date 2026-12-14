import { Link } from 'react-router-dom'
import { ArrowUpRight, FolderOpen } from 'lucide-react'
import { projectBanner } from '../../content/projectCovers'

export default function CatalogCard({ item }) {
  const banner = projectBanner(item)
  const image = banner ?? item.image
  return (
    <Link to={`/projects/${item.slug}`} className="group flex h-full flex-col overflow-hidden rounded-2xl border border-white/10 bg-dark hover:border-emerald-300/40">
      <div className="grid aspect-[16/9] place-items-center overflow-hidden bg-gradient-to-br from-emerald-950/40 to-darker">
        {image
          ? <img src={image} alt="" loading="lazy" decoding="async"
              className={`h-full w-full ${banner ? 'bg-[#0b101b] object-contain' : 'object-cover'}`} />
          : <FolderOpen size={34} aria-hidden="true" className="text-emerald-300/70" />}
      </div>
      <div className="flex-1 p-5 font-sans">
        {item.category && <p className="mb-2 text-xs font-medium text-emerald-300">{item.category.name}</p>}
        <h3 className="flex items-center justify-between gap-2 font-semibold text-cream">
          {item.title}
          <ArrowUpRight size={16} aria-hidden="true" className="shrink-0 text-gray-400 group-hover:text-emerald-300" />
        </h3>
        <p className="mt-2 text-sm leading-relaxed text-gray-300">{item.short_description}</p>
      </div>
    </Link>
  )
}
