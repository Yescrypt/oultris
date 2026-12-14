import { useEffect, useRef } from 'react'
import { useLocation } from 'react-router-dom'
import Navbar from './Navbar'
import Footer from './Footer'
import HeroScene from '../scene/HeroScene'

const sceneRoutes = new Set(['about', 'projects', 'resume', 'contact'])

export default function Layout({ children }) {
  const { pathname } = useLocation()
  const mainRef = useRef(null)
  const section = pathname.split('/')[1]
  const variant = sceneRoutes.has(section) ? section : 'other'

  useEffect(() => {
    window.scrollTo({ top: 0, behavior: 'instant' })
  }, [pathname])

  return (
    <div className="min-h-screen bg-darker flex flex-col">
      <Navbar />
      <main ref={mainRef} className={pathname === '/' ? 'flex-1 pt-16' : 'oultris-inner-page flex-1 pt-16'}>
        {pathname !== '/' && <HeroScene key={variant} heroRef={mainRef} variant={variant} />}
        {children}
      </main>
      <Footer />
    </div>
  )
}
