import { Download, ExternalLink, FileText } from 'lucide-react'

const pdf = '/Omadbek-Xusanboyev-CV.pdf'

export default function ResumePage() {
  return (
    <div className="oultris-resume-page mx-auto max-w-7xl px-4 py-12 font-sans sm:px-6 lg:px-8">
      <section aria-labelledby="resume-title" className="max-w-2xl rounded-2xl border border-white/10 bg-dark/85 p-6 backdrop-blur-sm sm:p-10">
        <div className="flex items-center gap-3 text-sm text-emerald-300">
          <FileText size={20} aria-hidden="true" />
          <span>CV · PDF · 1 sahifa</span>
        </div>
        <h1 id="resume-title" className="mt-5 text-4xl font-bold tracking-tight text-cream sm:text-5xl">
          Omadbek Xusanboyev
        </h1>
        <p className="mt-3 max-w-xl text-lg leading-relaxed text-gray-300">
          Web va API pentest, full-stack dasturlash va kiberxavfsizlik mentorligi bo‘yicha tajribam.
        </p>
        <a href="https://oultris-cv.vercel.app/" className="mt-4 inline-flex items-center gap-2 text-sm font-medium text-emerald-300 hover:underline">
          <img src="/oultris.jpeg" alt="" width="18" height="18" className="rounded" />
          Oultris <ExternalLink size={13} aria-hidden="true" />
        </a>
        <div className="mt-8 flex flex-wrap gap-3 border-t border-white/10 pt-6">
          <a href={pdf} target="_blank" rel="noopener" className="btn-primary">
            PDF’ni ochish <ExternalLink size={16} aria-hidden="true" />
          </a>
          <a href={pdf} download="Omadbek-Xusanboyev-CV.pdf" className="btn-outline">
            PDF’ni yuklab olish <Download size={16} aria-hidden="true" />
          </a>
        </div>
      </section>
    </div>
  )
}
