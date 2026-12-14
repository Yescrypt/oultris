import { ArrowUpRight, Code2, Fingerprint, Radar, Server, ShieldCheck, Sparkles } from 'lucide-react'
import { Link } from 'react-router-dom'

const capabilities = [
  {
    title: 'Ilova va API xavfsizligi',
    icon: ShieldCheck,
    description: 'Autentifikatsiya, ruxsatlar va ma’lumot oqimini baholayman. Topilmalarni ta’siri, dalillari va tuzatish tavsiyalari bilan hujjatlashtiraman.',
    tools: 'OWASP Top 10 (Web, API, LLM), Burp Suite, ZAP, Nuclei, sqlmap',
  },
  {
    title: 'Tarmoq va zaiflik auditi',
    icon: Fingerprint,
    description: 'Tarmoq xizmatlari va konfiguratsiyalarni tekshiraman, skaner topilmalarini qo‘lda baholayman.',
    tools: 'Nmap, Naabu, Wireshark, Nessus, OpenVAS, Metasploit',
  },
  {
    title: 'OSINT va SOC',
    icon: Radar,
    description: 'Ochiq manbalardagi texnik ma’lumotlarni solishtiraman. Loglarni ko‘rib chiqish va tahdid indikatorlarini tekshirish bilan ishlayman.',
    tools: 'Shodan, Censys, urlscan.io, Maltego, theHarvester, VirusTotal, ExifTool',
  },
  {
    title: 'Full-stack veb-dasturlash',
    icon: Code2,
    description: 'Veb-ilovani noldan quraman. Frontend, backend, REST API va ma’lumotlar bazasini bog‘lab, serverga joylayman.',
    tools: 'React, Tailwind CSS, Python, Django REST Framework, Go, PostgreSQL, SQLite',
  },
  {
    title: 'Linux va deploy',
    icon: Server,
    description: 'Linux serverlarni boshqaraman, xizmatlarni kuzataman va takroriy ishlarni Bash bilan avtomatlashtiraman.',
    tools: 'Linux, Bash, Docker, Git, GitHub Actions',
  },
  {
    title: 'AI va LLM',
    icon: Sparkles,
    description: 'AI yordamchilarini loyiha konteksti va ko‘rsatmalariga moslayman. Kod va malware tahlilida chiqqan xulosalarni test va dalillar bilan tekshiraman.',
    tools: 'Claude, ChatGPT, DeepSeek',
  },
]

const projects = [
  { title: 'ToolBook', href: 'https://yescrypt.github.io/ToolBook/', description: 'Go va SQLite asosidagi oflayn veb-ilova. 8 000+ buyruq o‘zbek va ingliz tillarida izohlangan.' },
  { title: 'DSIPS', href: 'https://github.com/Yescrypt/DSIPS', description: 'Linux uchun shubhali trafikni aniqlash, avtomatik bloklash va ogohlantirish tizimi.' },
  { title: 'LIDS', href: 'https://github.com/Yescrypt/lids', description: 'Linux serverlarida faoliyatni kuzatadigan va shubhali hodisalar haqida xabar beradigan yengil agent.' },
]

export default function AboutPage() {
  return (
    <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6 sm:py-16 lg:px-8">
      <section className="oultris-about-intro grid max-w-4xl gap-8 border-b border-white/10 pb-12">
        <div>
          <h1 className="text-4xl font-bold tracking-tight text-cream sm:text-5xl">Omadbek Xusanboyev</h1>
          <p className="mt-4 text-lg text-emerald-300">Web & API Penetration Tester · Full-Stack Developer · Cybersecurity Mentor</p>
          <p className="mt-5 max-w-2xl leading-relaxed text-gray-300">
            Toshkentda veb-ilovalar, API va tarmoqlar xavfsizligi bo‘yicha ishlayman. Ilovani noldan qurish tajribam yangi tizimlarda so‘rovlar va ma’lumotlar qanday oqishini tushunib, tekshiruvni rejalashga yordam beradi.
          </p>
          <Link to="/contact" className="btn-primary mt-6">Bog‘lanish <ArrowUpRight size={16} /></Link>
        </div>
        <div className="grid max-w-3xl gap-5 rounded-2xl border border-white/10 bg-dark/85 p-6 backdrop-blur-sm sm:grid-cols-2">
          <div>
            <h2 className="font-semibold text-cream">INFONEX · Penetration Tester</h2>
            <p className="mt-1 text-sm text-gray-400">Veb-ilova xavfsizligini baholash va texnik hisobot tayyorlash.</p>
          </div>
          <div className="border-t border-white/10 pt-4 sm:border-l sm:border-t-0 sm:pl-5 sm:pt-0">
            <h2 className="font-semibold text-cream">IT House Education · Mentor</h2>
            <p className="mt-1 text-sm text-gray-400">70+ o‘quvchiga Linux, veb-xavfsizlik, OSINT va pentest asoslari bo‘yicha amaliy yo‘l-yo‘riq berdim.</p>
          </div>
        </div>
      </section>
      <section className="py-12">
        <h2 className="text-2xl font-semibold text-cream">Ish yo‘nalishlari</h2>
        <div className="mt-6 grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {capabilities.map(({ title, icon: Icon, description, tools }) => (
            <article key={title} className="rounded-2xl border border-white/10 bg-dark p-5">
              <Icon aria-hidden="true" className="mb-4 text-emerald-300" size={22} />
              <h3 className="text-lg font-semibold text-cream">{title}</h3>
              <p className="mt-2 text-sm leading-relaxed text-gray-300">{description}</p>
              <p className="mt-4 border-t border-white/10 pt-3 text-xs leading-relaxed text-gray-400">{tools}</p>
            </article>
          ))}
        </div>
      </section>
      <section aria-labelledby="selected-projects" className="border-t border-white/10 pt-9">
        <h2 id="selected-projects" className="text-2xl font-semibold text-cream">Tanlangan loyihalar</h2>
        <ul className="mt-4 divide-y divide-white/10">
          {projects.map(({ title, href, description }) => (
            <li key={title} className="py-4">
              <a href={href} className="inline-flex items-center gap-1.5 font-semibold text-emerald-300 hover:underline">
                {title} <ArrowUpRight size={14} aria-hidden="true" />
              </a>
              <p className="mt-1 text-sm text-gray-300">{description}</p>
            </li>
          ))}
        </ul>
      </section>
    </div>
  )
}
