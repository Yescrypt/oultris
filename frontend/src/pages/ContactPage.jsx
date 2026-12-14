import { ArrowUpRight, Github, Linkedin, Mail, MapPin, Send } from 'lucide-react'
import { email, gmailUrl, telegramHandle, telegramUrl } from '../content/contactLinks'

const links = [
  { icon: Mail, label: 'Gmail', value: email, href: gmailUrl },
  { icon: Send, label: 'Telegram', value: telegramHandle, href: telegramUrl },
  { icon: Github, label: 'GitHub', value: 'github.com/Yescrypt', href: 'https://github.com/Yescrypt' },
  { icon: Linkedin, label: 'LinkedIn', value: 'linkedin.com/in/oultris', href: 'https://www.linkedin.com/in/oultris' },
]

export default function ContactPage() {
  return (
    <section className="oultris-contact-page mx-auto max-w-7xl px-4 py-12 font-sans sm:px-6 lg:px-8">
      <h1 className="text-4xl font-bold tracking-tight text-cream sm:text-5xl">Bog‘lanish</h1>
      <p className="mt-4 max-w-xl text-lg leading-relaxed text-gray-300">
        Pentest, loyiha bo‘yicha hamkorlik yoki kiberxavfsizlik mentorligi haqida yozishingiz mumkin.
      </p>
      <p className="mt-5 flex items-center gap-2 text-sm text-gray-400"><MapPin size={16} aria-hidden="true" /> Toshkent, O‘zbekiston</p>
      <ul className="mt-9 max-w-xl divide-y divide-white/10 overflow-hidden rounded-2xl border border-white/10 bg-dark">
        {links.map(({ icon: Icon, label, value, href }) => (
          <li key={label}>
            <a href={href} className="group flex items-center gap-4 p-4 hover:bg-white/5 sm:p-5">
              <Icon size={20} aria-hidden="true" className="shrink-0 text-emerald-300" />
              <span className="min-w-0 flex-1">
                <span className="block font-semibold text-cream">{label}</span>
                <span className="break-all text-sm text-gray-400 group-hover:text-gray-200">{value}</span>
              </span>
              <ArrowUpRight size={18} aria-hidden="true" className="shrink-0 text-gray-400" />
            </a>
          </li>
        ))}
      </ul>
    </section>
  )
}
