import { useState } from 'react'
import { Link, NavLink, useLocation } from 'react-router-dom'
import { Menu, X } from 'lucide-react'
import Brand from '../common/Brand'

const navigation = [
  { to: '/', label: 'Bosh sahifa', end: true },
  { to: '/about', label: 'Men haqimda' },
  { to: '/projects', label: 'Loyihalar' },
  { to: '/resume', label: 'CV' },
  { to: '/contact', label: 'Aloqa' },
]

export default function Navbar() {
  const { pathname } = useLocation()
  const [openOn, setOpenOn] = useState(null)
  const open = openOn === pathname

  return (
    <header className="fixed inset-x-0 top-0 z-50 border-b border-white/10 bg-darker/95 backdrop-blur-md">
      <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8">
        <Link to="/" className="font-mono text-xl font-bold tracking-tight" onClick={() => setOpenOn(null)}>
          <Brand />
        </Link>
        <nav aria-label="Asosiy menyu" className="hidden items-center gap-1 md:flex">
          {navigation.map(({ to, label, end }) => (
            <NavLink key={to} to={to} end={end} className={({ isActive }) =>
              `rounded-md px-3 py-2 text-sm ${isActive ? 'bg-white/10 text-cream' : 'text-gray-400 hover:text-cream'}`
            }>{label}</NavLink>
          ))}
        </nav>
        <button
          type="button"
          aria-label={open ? 'Menyuni yopish' : 'Menyuni ochish'}
          aria-expanded={open}
          aria-controls="mobile-menu"
          className="inline-flex h-10 w-10 items-center justify-center rounded-md text-cream hover:bg-white/10 md:hidden"
          onClick={() => setOpenOn(open ? null : pathname)}
        >
          {open ? <X size={22} /> : <Menu size={22} />}
        </button>
      </div>
      {open && (
        <nav id="mobile-menu" aria-label="Mobil menyu" className="border-t border-white/10 px-4 py-3 md:hidden">
          {navigation.map(({ to, label, end }) => (
            <NavLink key={to} to={to} end={end} onClick={() => setOpenOn(null)} className={({ isActive }) =>
              `block rounded-md px-3 py-2.5 text-sm ${isActive ? 'bg-white/10 text-cream' : 'text-gray-400 hover:text-cream'}`
            }>{label}</NavLink>
          ))}
        </nav>
      )}
    </header>
  )
}
