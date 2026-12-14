import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { ArrowDown, ArrowRight, FileText } from 'lucide-react'
import CatalogCard from '../components/common/CatalogCard'
import HeroScene from '../components/scene/HeroScene'
import { itemsFrom, projectsAPI } from '../api'

function HeroSection() {
  const heroRef = useRef(null)
  const stageRef = useRef(null)

  return (
    <section ref={heroRef} className="oultris-hero">
      <div ref={stageRef} className="oultris-hero__stage">
        <HeroScene stageRef={stageRef} heroRef={heroRef} />
        <div className="oultris-hero__content">
          <p className="oultris-hero__role">Web &amp; API Penetration Tester</p>
          <h1 className="oultris-hero__title">Oultris</h1>
          <p className="oultris-hero__name">Omadbek Xusanboyev</p>
          <p className="oultris-hero__intro">
            Veb-ilovalar va API xavfsizligini tekshiraman, full-stack loyihalar quraman va kiberxavfsizlik bo‘yicha mentorlik qilaman.
          </p>
          <div className="oultris-hero__actions">
            <Link to="/projects" className="oultris-hero__primary">
              Loyihalar <ArrowRight size={17} aria-hidden="true" />
            </Link>
            <Link to="/resume" className="oultris-hero__secondary">
              <FileText size={16} aria-hidden="true" /> CV’ni ko‘rish
            </Link>
          </div>
        </div>
        <a href="#portfolio" className="oultris-hero__scroll">
          <ArrowDown size={16} aria-hidden="true" /> Portfolioni ko‘rish
        </a>
      </div>
    </section>
  )
}

function FeaturedSection() {
  const [items, setItems] = useState([])

  useEffect(() => {
    const controller = new AbortController()
    projectsAPI.getFeatured(controller.signal)
      .then(({ data }) => setItems(itemsFrom(data).slice(0, 6)))
      .catch(() => {})
    return () => controller.abort()
  }, [])

  if (!items.length) return null

  return (
    <section className="mx-auto max-w-7xl px-4 pb-12 sm:px-6 lg:px-8">
      <div className="mb-5 flex flex-wrap items-baseline justify-between gap-3">
        <h2 className="text-2xl font-bold text-cream">Tanlangan loyihalar</h2>
        <Link to="/projects" className="inline-flex items-center gap-1.5 text-sm text-emerald-300">
          Barchasini ko‘rish <ArrowRight size={15} aria-hidden="true" />
        </Link>
      </div>
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {items.map(item => <CatalogCard key={item.id} item={item} />)}
      </div>
    </section>
  )
}

export default function HomePage() {
  return (
    <div className="oultris-home font-sans">
      <HeroSection />
      <section id="portfolio" className="oultris-practice">
        <div className="oultris-practice__inner">
          <h2>Ish yo‘nalishlari</h2>
          <div className="oultris-practice__grid">
            <article>
              <h3>Ilova xavfsizligi</h3>
              <p>Veb, API va tarmoq tekshiruvlari. Topilmalarni dalillar va tuzatish tavsiyalari bilan hujjatlashtiraman.</p>
            </article>
            <article>
              <h3>Full-stack dasturlash</h3>
              <p>Frontend, backend va ma’lumotlar bazasini bog‘lab, veb-loyihani Linux servergacha olib boraman.</p>
            </article>
            <article>
              <h3>70+ o‘quvchiga mentorlik</h3>
              <p>Veb-xavfsizlik, OSINT va pentest bo‘yicha amaliy mashg‘ulotlar o‘tkazaman.</p>
            </article>
          </div>
          <Link to="/about" className="oultris-practice__link">Men haqimda <ArrowRight size={16} aria-hidden="true" /></Link>
        </div>
      </section>
      <div className="pt-12">
        <FeaturedSection />
      </div>
      <section className="mx-auto max-w-7xl px-4 pb-14 sm:px-6 lg:px-8">
        <div className="flex flex-col gap-5 rounded-2xl border border-white/10 bg-dark p-6 sm:flex-row sm:items-center sm:justify-between sm:p-8">
          <div>
            <h2 className="text-xl font-semibold text-cream">CV</h2>
            <p className="mt-2 text-sm text-gray-300">Ish tajribam, texnik ko‘nikmalarim va loyihalarim bir sahifada.</p>
          </div>
          <Link to="/resume" className="btn-outline w-fit">
            <FileText size={16} aria-hidden="true" /> CV’ni ko‘rish
          </Link>
        </div>
      </section>
    </div>
  )
}
