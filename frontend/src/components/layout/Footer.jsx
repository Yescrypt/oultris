import { Link } from 'react-router-dom'
import Brand from '../common/Brand'
import { gmailUrl, telegramUrl } from '../../content/contactLinks'

export default function Footer() {
  return (
    <footer className="mt-auto border-t border-white/10 bg-dark">
      <div className="mx-auto flex max-w-7xl flex-col gap-5 px-4 py-8 sm:flex-row sm:items-center sm:justify-between sm:px-6 lg:px-8">
        <Link to="/" className="w-fit font-mono text-lg font-bold"><Brand /></Link>
        <p className="font-sans text-sm text-gray-400">© {new Date().getFullYear()} Omadbek Xusanboyev</p>
        <div className="flex flex-wrap gap-4 font-sans text-sm text-gray-300">
          <Link to="/resume" className="hover:text-cream">CV</Link>
          <Link to="/contact" className="hover:text-cream">Aloqa</Link>
          <a href={gmailUrl} className="hover:text-cream">Gmail</a>
          <a href={telegramUrl} className="hover:text-cream">Telegram</a>
        </div>
      </div>
    </footer>
  )
}
